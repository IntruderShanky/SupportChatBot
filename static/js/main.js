var activeDialog = null;

function showDialog(id) {
    var background = document.getElementById('dialog-background');
    background.style.visibility = "visible";
    var dialog = document.getElementById(id);
    activeDialog = dialog;
    dialog.style.display = 'flex'
}

function closeDialog() {
    var background = document.getElementById('dialog-background');
    background.style.visibility = "hidden";
    activeDialog.style.display = 'none';
    activeDialog = null;
}

function updateImagePreview(position) {
    const filInput = document.getElementById(`${position}_input`)
    const file = filInput.files[0];
    let previewBox = document.getElementById(`${position}_preview`);
    const deleteInput = document.getElementById(`${position}_delete`);

    if (file && file.type.startsWith("image/")) {
        const reader = new FileReader();
        reader.onload = function (e) {
            previewBox.src = `${e.target.result}`;
            deleteInput.value = false;
        };
        reader.readAsDataURL(file);
    } else {
        filInput.value = "";
        previewBox.src = "/static/images/placeholder_image.png";
        deleteInput.value = true;
        alert("Please upload a valid image.");
    }
}
