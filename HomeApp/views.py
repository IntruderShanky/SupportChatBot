import os

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.template import loader
from django.views.decorators.csrf import csrf_exempt

from HomeApp.main_helper import get_default_data
from HomeApp.models import ChatHistory, UploadedDocument
from HomeApp.services import pdf_to_text, add_document_to_index, generate_answer
from SupportChat.settings import MEDIA_ROOT


# Create your views here.
def main_home_view(request):
    template = loader.get_template('base/main_page.html')
    context = get_default_data(request)
    # create session if not exists
    if not request.session.session_key:
        request.session.create()
    session_id = request.session.session_key
    # load last 10 messages for display
    messages = ChatHistory.objects.filter(session_id=session_id).order_by("timestamp")[:50]
    context["messages"] = messages
    return HttpResponse(template.render(context, request))


@csrf_exempt
def upload_pdf(request):
    """Admin / client uploads PDF to add to company knowledge"""
    if request.method == "POST":
        file = request.FILES.get("file")
        if not file:
            return JsonResponse({"error": "No file uploaded"}, status=400)
        # save to disk temp
        path = MEDIA_ROOT
        os.makedirs(path, exist_ok=True)
        file_path = os.path.join(path, file.name)
        with open(file_path, "wb") as f:
            for chunk in file.chunks():
                f.write(chunk)
        # extract text
        text = pdf_to_text(file_path)
        # save doc model
        UploadedDocument.objects.create(filename=file.name, text=text)
        # index chunks
        num = add_document_to_index(file.name, text)
        return JsonResponse({"status": "ok", "chunks_indexed": num})
    return JsonResponse({"error": "POST required"}, status=400)


def get_response(request):
    """
    Query endpoint used by frontend.
    Rehydrates history from DB, builds a short 'history' text, retrieves relevant context and calls local LLM.
    """
    q = request.GET.get("message", "").strip()
    if not q:
        return JsonResponse({"error": "No message provided"}, status=400)

    # ensure session
    if not request.session.session_key:
        request.session.create()
    session_id = request.session.session_key

    # rehydrate history (last N pairs)
    entries = ChatHistory.objects.filter(session_id=session_id).order_by("-timestamp")[:8]
    # create printable history in chronological order
    history_lines = []
    for e in reversed(entries):
        history_lines.append(f"User: {e.message}")
        history_lines.append(f"Assistant: {e.response}")
    history_text = "\n".join(history_lines)

    # generate answer using RAG + local LLM
    answer = generate_answer(q, history_text, top_k=2)

    # save to db
    ChatHistory.objects.create(session_id=session_id, user="user", message=q, response=answer)

    return JsonResponse({"reply": answer})
