// Paste your YouTube video ID here once the demo video is uploaded (the part after "v=" in the link).
const DEMO_VIDEO_ID = "";

const box = document.getElementById("video");
if (DEMO_VIDEO_ID) {
  box.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${DEMO_VIDEO_ID}" title="BriefReady 60-second demo"
    allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe>`;
} else {
  box.innerHTML = `<div class="videoPh"><p><b>Demo video coming soon.</b></p>
    <p>Meanwhile, try it yourself in under a minute:</p>
    <a href="/app?example=bakery" class="primary btn">Open the bakery example →</a></div>`;
}
