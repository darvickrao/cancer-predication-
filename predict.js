/**
 * OncoDiagnose — Predict Page JavaScript
 * Handles drag & drop, file selection, image preview, and API prediction.
 */

document.addEventListener("DOMContentLoaded", () => {

    // ── Elements
    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("file-input");
    const previewSec = document.getElementById("preview-section");
    const previewImg = document.getElementById("preview-img");
    const previewInfo = document.getElementById("preview-info");
    const clearBtn = document.getElementById("clear-btn");
    const predictBtn = document.getElementById("predict-btn");
    const predictBtnTxt = document.getElementById("predict-btn-text");

    // Results
    const resultsIdle = document.getElementById("results-idle");
    const resultsLoading = document.getElementById("results-loading");
    const resultsContent = document.getElementById("results-content");
    const resultsError = document.getElementById("results-error");
    const resetBtn = document.getElementById("reset-btn");
    const errorResetBtn = document.getElementById("error-reset-btn");
    const errorMsg = document.getElementById("error-msg");

    // Result fields
    const resultBadge = document.getElementById("result-badge");
    const resultConf = document.getElementById("result-confidence");
    const resultLabelDesc = document.getElementById("result-label-desc");
    const confPct = document.getElementById("conf-pct");
    const confBar = document.getElementById("conf-bar");
    const cancerPct = document.getElementById("cancer-pct");
    const cystPct = document.getElementById("cyst-pct");
    const cancerBar = document.getElementById("cancer-bar");
    const cystBar = document.getElementById("cyst-bar");
    const resultImgWrap = document.getElementById("result-img-wrap");
    const resultImg = document.getElementById("result-img");

    let selectedFile = null;

    // ── State helpers
    function showResults(state) {
        resultsIdle.style.display = state === "idle" ? "flex" : "none";
        resultsLoading.style.display = state === "loading" ? "flex" : "none";
        resultsContent.style.display = state === "done" ? "block" : "none";
        resultsError.style.display = state === "error" ? "flex" : "none";

        // Center alignment when idle or loading
        const card = document.getElementById("results-card");
        if (state === "done") {
            card.style.alignItems = "stretch";
            card.style.justifyContent = "flex-start";
        } else {
            card.style.alignItems = "center";
            card.style.justifyContent = "center";
        }
    }

    function setFile(file) {
        selectedFile = file;
        const url = URL.createObjectURL(file);
        previewImg.src = url;
        previewSec.style.display = "block";
        previewInfo.textContent = `${file.name}  ·  ${(file.size / 1024).toFixed(1)} KB`;
        predictBtn.disabled = false;
        showResults("idle");
    }

    function clearFile() {
        selectedFile = null;
        fileInput.value = "";
        previewSec.style.display = "none";
        previewImg.src = "";
        predictBtn.disabled = true;
        showResults("idle");
    }

    // ── Drop zone
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", e => { e.preventDefault(); dropzone.classList.add("drag-over"); });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("drag-over"));
    dropzone.addEventListener("drop", e => {
        e.preventDefault(); dropzone.classList.remove("drag-over");
        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith("image/")) setFile(file);
    });
    fileInput.addEventListener("change", () => {
        if (fileInput.files[0]) setFile(fileInput.files[0]);
    });
    clearBtn.addEventListener("click", clearFile);
    resetBtn.addEventListener("click", clearFile);
    errorResetBtn.addEventListener("click", clearFile);

    // ── Predict
    predictBtn.addEventListener("click", async () => {
        if (!selectedFile) return;

        // Start loading
        predictBtn.disabled = true;
        predictBtnTxt.textContent = "Analysing...";
        showResults("loading");

        const formData = new FormData();
        formData.append("image", selectedFile);

        try {
            const res = await fetch("/api/predict", { method: "POST", body: formData });
            const data = await res.json();

            if (!res.ok || data.error) {
                throw new Error(data.error || "Prediction failed");
            }

            renderResult(data);

        } catch (err) {
            errorMsg.textContent = err.message || "Something went wrong. Please try again.";
            showResults("error");
        } finally {
            predictBtn.disabled = false;
            predictBtnTxt.innerHTML = `
        <svg width="18" height="18" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
        </svg>
        Run Prediction`;
        }
    });

    function renderResult(data) {
        const label = data.label;     // "Cancer" or "Cyst"
        const conf = data.confidence; // 0-100 float
        const probs = data.probabilities;

        const isCancer = label === "Cancer";

        // Badge
        resultBadge.textContent = `● ${label.toUpperCase()} DETECTED`;
        resultBadge.className = `result-badge ${isCancer ? "cancer-badge" : "cyst-badge"}`;

        // Confidence
        resultConf.textContent = `${conf.toFixed(1)}%`;
        resultLabelDesc.textContent = `${label} Confidence Score`;

        // Confidence bar
        confPct.textContent = `${conf.toFixed(1)}%`;
        confBar.className = `conf-bar-fill ${isCancer ? "cancer-fill" : "cyst-fill"}`;
        setTimeout(() => { confBar.style.width = conf + "%"; }, 50);

        // Per-class probs
        const cp = probs["Cancer"] || 0;
        const cy = probs["Cyst"] || 0;
        cancerPct.textContent = `${cp.toFixed(1)}%`;
        cystPct.textContent = `${cy.toFixed(1)}%`;
        setTimeout(() => {
            cancerBar.style.width = cp + "%";
            cystBar.style.width = cy + "%";
        }, 100);

        // Uploaded image
        if (data.image_url) {
            resultImg.src = data.image_url;
            resultImgWrap.style.display = "flex";
        }

        showResults("done");

        // Scroll to results on mobile
        if (window.innerWidth <= 768) {
            document.getElementById("results-card").scrollIntoView({ behavior: "smooth", block: "start" });
        }
    }

    // Initial state
    showResults("idle");
});
