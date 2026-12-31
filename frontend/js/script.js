
const API_URL = "http://127.0.0.1:8000";


// Get HTML elements
const videoUrlInput = document.getElementById("videoUrl");
const loadVideoBtn = document.getElementById("loadVideoBtn");
const processVideoBtn = document.getElementById("processVideoBtn");
const youtubePlayer = document.getElementById("youtubePlayer");
const videoStatus = document.getElementById("videoStatus");

const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const chatMessages = document.getElementById("chatMessages");


// Store current video information
let currentVideoId = null;
let isProcessed = false;
let isAsking = false;


// Extract YouTube video ID
function extractVideoId(url) {

    try {
        const parsedUrl = new URL(url);

        let videoId = "";

        if (parsedUrl.hostname === "youtu.be" ||
            parsedUrl.hostname === "www.youtu.be") {

            videoId = parsedUrl.pathname.slice(1);

        } else if (
            ["youtube.com", "www.youtube.com",
             "m.youtube.com", "youtube-nocookie.com",
             "www.youtube-nocookie.com"].includes(parsedUrl.hostname)
        ) {

            if (parsedUrl.pathname === "/watch") {
                videoId = parsedUrl.searchParams.get("v") || "";

            } else {
                const match = parsedUrl.pathname.match(
                    /^\/(?:shorts|embed|live)\/([^/]+)/
                );

                videoId = match ? match[1] : "";
            }
        }

        return /^[A-Za-z0-9_-]{11}$/.test(videoId)
            ? videoId
            : null;

    } catch {
        return null;
    }
}


// Display a message in chat
function addMessage(message, type) {

    const messageElement = document.createElement("div");

    messageElement.className =
        type === "user" ? "user-message" : "bot-message";

    // textContent prevents HTML injection
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageElement;
}


// Format seconds into MM:SS
function formatTimestamp(seconds) {

    const totalSeconds = Math.floor(Number(seconds) || 0);

    const minutes = Math.floor(totalSeconds / 60);

    const remainingSeconds = totalSeconds % 60;

    return `${minutes}:${String(remainingSeconds).padStart(2, "0")}`;
}


// Display video in iframe
loadVideoBtn.addEventListener("click", () => {

    const url = videoUrlInput.value.trim();

    const videoId = extractVideoId(url);

    if (!videoId) {
        videoStatus.textContent = "Please enter a valid YouTube URL.";
        return;
    }

    currentVideoId = videoId;
    isProcessed = false;

    youtubePlayer.src =
        `https://www.youtube.com/embed/${videoId}`;

    processVideoBtn.disabled = false;

    questionInput.disabled = true;
    sendBtn.disabled = true;

    videoStatus.textContent =
        "Video loaded. Click Process Video to prepare the transcript.";

    chatMessages.replaceChildren();

    addMessage(
        "Your video is loaded. Process it to start asking questions.",
        "bot"
    );
});


// Send video to FastAPI
processVideoBtn.addEventListener("click", async () => {

    if (!currentVideoId) return;

    processVideoBtn.disabled = true;

    videoStatus.textContent = "Processing video transcript...";

    try {

        const response = await fetch(`${API_URL}/api/ingest`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                video_url: `https://www.youtube.com/watch?v=${currentVideoId}`
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Video processing failed.");
        }

        isProcessed = true;

        videoStatus.textContent =
            `Video processed successfully! ${data.chunks_stored} chunks stored.`;

        questionInput.disabled = false;
        sendBtn.disabled = false;

        addMessage(
            "Video processing completed! Ask me anything about this video.",
            "bot"
        );

    } catch (error) {

        videoStatus.textContent = `Error: ${error.message}`;

        processVideoBtn.disabled = false;
    }
});


// Send question to FastAPI
async function askQuestion() {

    const question = questionInput.value.trim();

    if (!question || !currentVideoId || !isProcessed || isAsking) {
        return;
    }

    isAsking = true;
    sendBtn.disabled = true;

    addMessage(question, "user");

    questionInput.value = "";

    const loadingMessage = addMessage(
        "Thinking...",
        "bot"
    );

    try {

        const response = await fetch(`${API_URL}/api/chat`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                video_id: currentVideoId,
                question: question
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to get an answer.");
        }

        loadingMessage.textContent = data.answer;

        // Display source timestamps
        if (data.sources && data.sources.length > 0) {

            const sourceHeading = document.createElement("p");
            sourceHeading.textContent = "Sources:";
            sourceHeading.style.fontWeight = "bold";

            loadingMessage.appendChild(sourceHeading);

            data.sources.forEach((source, index) => {

                const sourceElement = document.createElement("p");

                const start = formatTimestamp(source.start_time);
                const end = formatTimestamp(source.end_time);

                sourceElement.textContent =
                    `Source ${index + 1}: ${start} - ${end}`;

                loadingMessage.appendChild(sourceElement);

            });
        }

    } catch (error) {

        loadingMessage.textContent = `Error: ${error.message}`;

    } finally {

        isAsking = false;
        sendBtn.disabled = false;
        questionInput.focus();
    }
}


// Send button click
sendBtn.addEventListener("click", askQuestion);


// Press Enter to send a question
questionInput.addEventListener("keydown", (event) => {

    if (event.key === "Enter") {
        askQuestion();
    }

});
