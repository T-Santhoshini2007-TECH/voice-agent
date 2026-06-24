const talkBtn = document.getElementById("talkBtn");
const statusLine = document.getElementById("statusLine");
const ringProgress = document.querySelector(".ring-progress");
const transcriptArea = document.getElementById("transcriptArea");
const userTextEl = document.getElementById("userText");
const replyTextEl = document.getElementById("replyText");
const replyAudio = document.getElementById("replyAudio");

const RING_CIRCUMFERENCE = 578; // 2 * PI * 92, matches the SVG radius

let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let maxHoldTimer = null;

const MAX_RECORD_MS = 20000; // safety cap so a stuck hold doesn't record forever

function setStatus(text) {
  statusLine.textContent = text;
}

function setRingProgress(fraction) {
  const offset = RING_CIRCUMFERENCE * (1 - fraction);
  ringProgress.style.strokeDashoffset = String(offset);
}

async function startRecording() {
  if (isRecording) return;
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioChunks = [];
    mediaRecorder = new MediaRecorder(stream);

    mediaRecorder.ondataavailable = (e) => {
      if (e.data.size > 0) audioChunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
      stream.getTracks().forEach((track) => track.stop());
      handleRecordingComplete();
    };

    mediaRecorder.start();
    isRecording = true;
    talkBtn.classList.add("listening");
    setStatus("Listening...");
    setRingProgress(1);

    maxHoldTimer = setTimeout(stopRecording, MAX_RECORD_MS);
  } catch (err) {
    console.error(err);
    setStatus("Microphone access denied or unavailable.");
  }
}

function stopRecording() {
  if (!isRecording || !mediaRecorder) return;
  clearTimeout(maxHoldTimer);
  isRecording = false;
  talkBtn.classList.remove("listening");
  mediaRecorder.stop();
}

async function handleRecordingComplete() {
  if (audioChunks.length === 0) {
    setStatus("Hold the button and speak");
    return;
  }

  talkBtn.classList.add("thinking");
  setStatus("Thinking...");
  setRingProgress(0);

  const blob = new Blob(audioChunks, { type: "audio/webm" });
  const formData = new FormData();
  formData.append("file", blob, "command.webm");

  try {
    const res = await fetch("/api/voice", { method: "POST", body: formData });
    const data = await res.json();

    talkBtn.classList.remove("thinking");

    if (data.error) {
      setStatus(data.error);
      return;
    }

    userTextEl.textContent = data.transcript;
    replyTextEl.textContent = data.reply_text;
    transcriptArea.hidden = false;

    setStatus("Hold the button and speak");

    if (data.audio_url) {
      replyAudio.src = data.audio_url;
      replyAudio.hidden = false;
      replyAudio.play().catch(() => {
        // Autoplay can be blocked on first interaction on some mobile browsers;
        // the reply text is still visible either way.
      });
    }
  } catch (err) {
    console.error(err);
    talkBtn.classList.remove("thinking");
    setStatus("Something went wrong reaching the server.");
  }
}

// Press-and-hold to talk (mouse + touch)
talkBtn.addEventListener("mousedown", startRecording);
talkBtn.addEventListener("mouseup", stopRecording);
talkBtn.addEventListener("mouseleave", () => { if (isRecording) stopRecording(); });

talkBtn.addEventListener("touchstart", (e) => { e.preventDefault(); startRecording(); });
talkBtn.addEventListener("touchend", (e) => { e.preventDefault(); stopRecording(); });
