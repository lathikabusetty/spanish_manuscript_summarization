function extractText() {
  console.log("🟡 extractText() called");

  const fileInput = document.getElementById("fileInput");
  const pageInput = document.getElementById("pageInput");

  const file = fileInput.files[0];
  const pageNumber = parseInt(pageInput.value);

  if (!file || isNaN(pageNumber) || pageNumber <= 0) {
    alert("Please select a file and valid page number.");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);
  formData.append("page", pageNumber);

  fetch("http://127.0.0.1:5000/extract_page_text", {
    method: "POST",
    body: formData,
  })
    .then(res => res.json())
    .then(data => {
      console.log("✅ Text received:", data.text?.slice(0, 100) + "...");
      const extracted = document.getElementById("extractedText");
      const summaryBox = document.getElementById("summaryInput");

      if (data.text) {
        extracted.value = data.text;
        summaryBox.value = data.text;
      } else {
        extracted.value = "⚠️ No text extracted.";
      }
    })
    .catch(error => {
      console.error("❌ Error extracting:", error);
    });
}

function summarizeText() {
  console.log("🟡 summarizeText() called");

  const text = document.getElementById("summaryInput").value;

  if (!text.trim()) {
    alert("Please enter some text to summarize.");
    return;
  }

  fetch("http://127.0.0.1:5000/summarize_text", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text }),
  })
    .then(res => res.json())
    .then(data => {
      console.log("✅ Summary received:", data.summary?.slice(0, 100) + "...");
      document.getElementById("summaryOutput").innerText =
        data.summary || "⚠️ No summary returned.";
    })
    .catch(error => {
      console.error("❌ Error summarizing:", error);
      alert("Something went wrong while summarizing.");
    });
}
