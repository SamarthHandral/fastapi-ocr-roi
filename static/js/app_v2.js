console.log("app.js loaded");

// ============================
// DOM READY SAFETY
// ============================
window.onload = () => {
  // ============================
  // CANVAS + ROI DRAWING
  // ============================
  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");

  console.log("Canvas:", canvas);
  console.log("Samarth OCR Project");

  let startX = null,
    startY = null,
    endX = null,
    endY = null;
  let drawing = false;

  canvas.addEventListener("mousedown", (e) => {
    drawing = true;
    startX = e.offsetX;
    startY = e.offsetY;
    endX = startX;
    endY = startY;
  });

  canvas.addEventListener("mousemove", (e) => {
    if (!drawing) return;

    endX = e.offsetX;
    endY = e.offsetY;

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = "red";
    ctx.lineWidth = 2;
    ctx.strokeRect(startX, startY, endX - startX, endY - startY);
  });

  canvas.addEventListener("mouseup", () => {
    drawing = false;
  });

  // Touch support
  canvas.addEventListener("touchstart", (e) => {
    e.preventDefault();
    const t = e.touches[0];
    const r = canvas.getBoundingClientRect();
    startX = t.clientX - r.left;
    startY = t.clientY - r.top;
    endX = startX;
    endY = startY;
    drawing = true;
  });

  canvas.addEventListener("touchmove", (e) => {
    if (!drawing) return;
    e.preventDefault();

    const t = e.touches[0];
    const r = canvas.getBoundingClientRect();
    endX = t.clientX - r.left;
    endY = t.clientY - r.top;

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = "red";
    ctx.lineWidth = 2;
    ctx.strokeRect(startX, startY, endX - startX, endY - startY);
  });

  canvas.addEventListener("touchend", () => {
    drawing = false;
  });

  // ============================
  // SAVE ROI
  // ============================
  window.saveROI = function () {
    if (startX === null || startY === null || endX === null || endY === null) {
      alert("Please draw ROI first");
      return;
    }

    fetch("/set_roi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        x1: Math.min(startX, endX),
        y1: Math.min(startY, endY),
        x2: Math.max(startX, endX),
        y2: Math.max(startY, endY),
      }),
    })
      .then((res) => res.json())
      .then(() => alert("ROI Saved"));
  };

  // ============================
  // CAPTURE IMAGE
  // ============================

  window.capture = function () {
    let selectedMode = document.querySelector(
      'input[name="mode"]:checked',
    ).value;

    console.log("🔥 MODE CHECK:", selectedMode);

    fetch(`/capture?mode=${selectedMode}`, { method: "POST" })
      .then((res) => res.json())
      .then((data) => {
        console.log("CAPTURE RESPONSE:", data);

        document.getElementById("result").innerHTML = `
                <img src="/${data.image_path}?t=${Date.now()}" width="640">
                <p><b>Detected:</b> ${data.text ? data.text.join(" ") : "No text"}</p>
                <p><b>Mode:</b> ${data.mode}</p>
            `;
      });
  };
  //   window.capture = function () {
  //     // 🔥 get selected mode
  //     const selectedMode = document.querySelector(
  //       'input[name="mode"]:checked',
  //     ).value;
  //     console.log("Selected Mode:", selectedMode);

  //     fetch(`/capture?mode=${selectedMode}`, { method: "POST" })
  //       .then((res) => res.json())
  //       .then((data) => {
  //         console.log("CAPTURE RESPONSE:", data);

  //         if (data.status !== "success") {
  //           document.getElementById("result").innerHTML =
  //             "<p style='color:red'>Capture failed</p>";
  //           return;
  //         }

  //         document.getElementById("result").innerHTML = `
  //                     <img src="/${data.image_path}?t=${Date.now()}" width="640">
  //                     <p><b>Detected:</b> ${data.text ? data.text.join(" ") : "No text"}</p>
  //                     <p><b>Mode:</b> ${data.mode}</p>
  //                 `;
  //       })
  //       .catch((err) => {
  //         console.error(err);
  //         document.getElementById("result").innerHTML =
  //           "<p style='color:red'>Error during capture</p>";
  //       });
  //   };
};
