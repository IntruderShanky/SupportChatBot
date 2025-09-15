from datetime import datetime


def get_default_data(request, title="Support Chat | DigitalBitHub", description=""):
    context = {'title': title, 'current_date': datetime.today().date()}
    return context
