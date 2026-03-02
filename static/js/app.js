(() => {
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const fileName = document.getElementById("fileName");
  const uploadForm = document.getElementById("uploadForm");
  const askForm = document.getElementById("askForm");
  const loadingOverlay = document.getElementById("loadingOverlay");
  const loadingText = document.getElementById("loadingText");

  const showLoading = (message) => {
    if (!loadingOverlay) return;
    if (loadingText) {
      loadingText.textContent = message || "Traitement en cours...";
    }
    loadingOverlay.classList.add("visible");
    loadingOverlay.setAttribute("aria-hidden", "false");
  };

  const updateFileName = (fileList) => {
    if (!fileName) return;
    if (!fileList || fileList.length === 0) {
      fileName.textContent = "";
      return;
    }
    fileName.textContent = fileList[0].name;
  };

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());

    fileInput.addEventListener("change", () => {
      updateFileName(fileInput.files);
    });

    dropzone.addEventListener("dragover", (event) => {
      event.preventDefault();
      dropzone.classList.add("dragover");
    });

    dropzone.addEventListener("dragleave", () => {
      dropzone.classList.remove("dragover");
    });

    dropzone.addEventListener("drop", (event) => {
      event.preventDefault();
      dropzone.classList.remove("dragover");
      if (event.dataTransfer?.files?.length) {
        fileInput.files = event.dataTransfer.files;
        updateFileName(event.dataTransfer.files);
      }
    });
  }

  if (uploadForm) {
    uploadForm.addEventListener("submit", () => {
      showLoading("Upload du PDF en cours...");
    });
  }

  if (askForm) {
    askForm.addEventListener("submit", () => {
      showLoading("Analyse et generation de la reponse...");
    });
  }
})();
