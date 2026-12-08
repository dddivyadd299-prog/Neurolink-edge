
from flask import Flask, render_template_string, jsonify
import serial
import threading
import time
from collections import deque

app = Flask(__name__)

latest = {
    "ch1": "--",
    "ch2": "--",
    "connected": False,
    "last_update": 0
}

signal_history = deque(maxlen=300)


def read_eeg():
    while True:
        ser = None
        try:
            ser = serial.Serial("COM7", 115200, timeout=1)
            time.sleep(2)
            print("Arduino connected")

            while True:
                line = ser.readline().decode(
                    errors="ignore"
                ).strip()

                values = line.split(",")

                if len(values) == 2:
                    try:
                        ch1 = int(values[0])
                        ch2 = int(values[1])

                        latest["ch1"] = ch1
                        latest["ch2"] = ch2
                        latest["connected"] = True
                        latest["last_update"] = time.time()

                        signal_history.append(ch1)

                    except ValueError:
                        pass

        except Exception as e:
            print("EEG connection error:", e)
            latest["connected"] = False
            time.sleep(2)

        finally:
            if ser:
                ser.close()


threading.Thread(target=read_eeg, daemon=True).start()


PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>Patient Communication System</title>

<style>
body {
    font-family: Arial, sans-serif;
    background: #f1f4f8;
    text-align: center;
    padding: 20px;
}

.card {
    background: white;
    padding: 25px;
    margin: 20px auto;
    max-width: 600px;
    border-radius: 15px;
    box-shadow: 0 2px 8px #ccc;
}

h1 { color: #1a3c6e; }
#question { font-size: 27px; }

button {
    padding: 13px 22px;
    margin: 8px;
    font-size: 17px;
    cursor: pointer;
    border: 0;
    border-radius: 8px;
}

.lang, .restart {
    background: #2463a6;
    color: white;
}

.selected {
    background: #102f52;
    outline: 3px solid #9bc7f5;
}

.yes { background: #2eaf65; color: white; }
.no { background: #e0a12b; color: white; }

#alert {
    color: green;
    font-size: 25px;
    font-weight: bold;
}

.channel {
    font-size: 24px;
    color: #2463a6;
    font-weight: bold;
}

.connected { color: green; }
.disconnected { color: red; }

#eegGraph {
    width: 100%;
    background: #101827;
    border-radius: 10px;
}
</style>
</head>

<body>

<h1 id="heading">Patient Communication System</h1>

<div class="card">
    <h3 id="languageTitle">Select Language</h3>

    <button class="lang" id="enBtn"
    onclick="changeLanguage('en')">English</button>

    <button class="lang" id="taBtn"
    onclick="changeLanguage('ta')">தமிழ்</button>

    <button class="lang" id="hiBtn"
    onclick="changeLanguage('hi')">हिन्दी</button>
</div>

<div class="card">
    <h2>Live EEG Signal Capture</h2>

    <p>Connection:
       <b id="connection" class="disconnected">
       Connecting...
       </b>
    </p>

    <p>Channel 1:
       <span id="ch1" class="channel">--</span>
    </p>

    <p>Channel 2:
       <span id="ch2" class="channel">--</span>
    </p>

    <p id="signalStatus">Waiting for signal...</p>

    <canvas id="eegGraph" width="550" height="220"></canvas>

    <small>Live raw Channel 1 signal — not classified brain intent.</small>
</div>

<div class="card">
    <h2 id="questionTitle">Patient Question</h2>
    <h2 id="question">Starting...</h2>

    <h3 id="instruction">
    Imagine your response without physically moving.
    </h3>

    <p>
    <span id="timeText">Time remaining:</span>
    <b id="timer">6</b>
    <span id="secondsText">seconds</span>
    </p>

    <button class="yes" id="yesBtn"
    onclick="answer('YES')">YES</button>

    <button class="no" id="noBtn"
    onclick="answer('NO')">NO</button>
</div>

<div class="card">
    <h2 id="statusTitle">System Status</h2>
    <p id="status">Ready</p>
    <h2 id="alert"></h2>
</div>

<button class="restart" id="restartBtn"
onclick="restart()">Restart</button>

<script>

const data = {

en: {
    heading: "Patient Communication System",
    language: "Select Language",
    questionTitle: "Patient Question",
    instruction: "Imagine your response without physically moving.",
    time: "Time remaining:",
    seconds: "seconds",
    yes: "YES",
    no: "NO",
    statusTitle: "System Status",
    waiting: "Waiting for patient response",
    noResponse: "No response - Next question",
    noAnswer: "NO - Moving to next question",
    identified: "Patient need identified",
    alert: "CALL CAREGIVER!",
    alertVoice: "Patient needs assistance. Please call the caregiver.",
    completed: "All questions completed",
    finished: "Restarting questions in 10 seconds",
    restart: "Restart",
    questions: [
        "Do you need water?",
        "Do you need food?",
        "Do you need help?",
        "Do you need to call your caregiver?",
        "Are you feeling uncomfortable?"
    ]
},

ta: {
    heading: "நோயாளி தொடர்பு அமைப்பு",
    language: "மொழியைத் தேர்வு செய்க",
    questionTitle: "நோயாளிக்கான கேள்வி",
    instruction: "உடலை அசைக்காமல் உங்கள் பதிலை மனதில் கற்பனை செய்யுங்கள்.",
    time: "மீதமுள்ள நேரம்:",
    seconds: "விநாடிகள்",
    yes: "ஆம்",
    no: "இல்லை",
    statusTitle: "அமைப்பின் நிலை",
    waiting: "நோயாளியின் பதிலுக்காக காத்திருக்கிறது",
    noResponse: "பதில் இல்லை - அடுத்த கேள்வி",
    noAnswer: "இல்லை - அடுத்த கேள்விக்குச் செல்கிறது",
    identified: "நோயாளியின் தேவை கண்டறியப்பட்டது",
    alert: "பராமரிப்பாளரை அழைக்கவும்!",
    alertVoice: "நோயாளிக்கு உதவி தேவை. தயவுசெய்து பராமரிப்பாளரை அழைக்கவும்.",
    completed: "அனைத்து கேள்விகளும் முடிந்தன",
    finished: "10 விநாடிகளில் கேள்விகள் மீண்டும் தொடங்கும்",
    restart: "மீண்டும் தொடங்கு",
    questions: [
        "உங்களுக்கு தண்ணீர் வேண்டுமா?",
        "உங்களுக்கு உணவு வேண்டுமா?",
        "உங்களுக்கு உதவி வேண்டுமா?",
        "உங்கள் பராமரிப்பாளரை அழைக்க வேண்டுமா?",
        "உங்களுக்கு அசௌகரியமாக உள்ளதா?"
    ]
},

hi: {
    heading: "रोगी संचार प्रणाली",
    language: "भाषा चुनें",
    questionTitle: "रोगी के लिए प्रश्न",
    instruction: "बिना शारीरिक रूप से हिले अपने उत्तर की कल्पना करें।",
    time: "शेष समय:",
    seconds: "सेकंड",
    yes: "हाँ",
    no: "नहीं",
    statusTitle: "सिस्टम की स्थिति",
    waiting: "रोगी के उत्तर की प्रतीक्षा है",
    noResponse: "कोई उत्तर नहीं - अगला प्रश्न",
    noAnswer: "नहीं - अगले प्रश्न पर जा रहे हैं",
    identified: "रोगी की आवश्यकता पहचानी गई",
    alert: "देखभालकर्ता को बुलाएँ!",
    alertVoice: "रोगी को सहायता की आवश्यकता है। कृपया देखभालकर्ता को बुलाएँ।",
    completed: "सभी प्रश्न पूरे हो गए",
    finished: "10 सेकंड में प्रश्न फिर से शुरू होंगे",
    restart: "फिर से शुरू करें",
    questions: [
        "क्या आपको पानी चाहिए?",
        "क्या आपको भोजन चाहिए?",
        "क्या आपको मदद चाहिए?",
        "क्या आप अपने देखभालकर्ता को बुलाना चाहते हैं?",
        "क्या आप असहज महसूस कर रहे हैं?"
    ]
}

};

let language = "en";
let index = 0;
let seconds = 6;
let timer;
let nextTimer;
let active = false;


function speak(text) {

    speechSynthesis.cancel();

    const langCode = {
        en: "en-IN",
        ta: "ta-IN",
        hi: "hi-IN"
    };

    const prefix = {
        en: "en",
        ta: "ta",
        hi: "hi"
    };

    const voices = speechSynthesis.getVoices();

    const voice = voices.find(v =>
        v.lang.toLowerCase().startsWith(prefix[language])
        && v.localService
    ) || voices.find(v =>
        v.lang.toLowerCase().startsWith(prefix[language])
    );

    if (!voice) {
        document.getElementById("status").innerText =
        "Voice unavailable for this language";
        return;
    }

    const msg = new SpeechSynthesisUtterance(text);
    msg.voice = voice;
    msg.lang = langCode[language];
    msg.rate = 0.85;
    msg.volume = 1;

    speechSynthesis.speak(msg);
}


function updateLanguage() {

    const d = data[language];

    document.getElementById("heading").innerText = d.heading;
    document.getElementById("languageTitle").innerText = d.language;
    document.getElementById("questionTitle").innerText = d.questionTitle;
    document.getElementById("instruction").innerText = d.instruction;
    document.getElementById("timeText").innerText = d.time;
    document.getElementById("secondsText").innerText = d.seconds;
    document.getElementById("yesBtn").innerText = d.yes;
    document.getElementById("noBtn").innerText = d.no;
    document.getElementById("statusTitle").innerText = d.statusTitle;
    document.getElementById("restartBtn").innerText = d.restart;

    ["en", "ta", "hi"].forEach(l => {
        document.getElementById(l + "Btn")
        .classList.toggle("selected", l === language);
    });
}


function changeLanguage(lang) {

    language = lang;
    updateLanguage();

    if (active) {
        document.getElementById("question").innerText =
        data[language].questions[index];

        document.getElementById("status").innerText =
        data[language].waiting;

        speak(data[language].questions[index]);
    }
}


function showQuestion() {

    const d = data[language];

    clearInterval(timer);
    clearTimeout(nextTimer);

    if (index >= d.questions.length) {

        active = false;
        seconds = 10;

        document.getElementById("question").innerText = d.completed;
        document.getElementById("status").innerText = d.finished;
        document.getElementById("timer").innerText = seconds;

        nextTimer = setInterval(() => {
            seconds--;
            document.getElementById("timer").innerText = seconds;

            if (seconds <= 0) {
                clearInterval(nextTimer);
                index = 0;
                showQuestion();
            }
        }, 1000);

        return;
    }

    active = true;
    seconds = 6;

    document.getElementById("timer").innerText = seconds;
    document.getElementById("alert").innerText = "";
    document.getElementById("status").innerText = d.waiting;
    document.getElementById("question").innerText =
    d.questions[index];

    speak(d.questions[index]);

    timer = setInterval(() => {
        seconds--;
        document.getElementById("timer").innerText = seconds;

        if (seconds <= 0) {
            clearInterval(timer);

            if (active) {
                active = false;

                document.getElementById("status").innerText =
                data[language].noResponse;

                index++;
                nextTimer = setTimeout(showQuestion, 1000);
            }
        }
    }, 1000);
}


function answer(value) {

    if (!active) return;

    active = false;
    clearInterval(timer);
    clearTimeout(nextTimer);

    const d = data[language];

    if (value === "YES") {
        document.getElementById("status").innerText = d.identified;
        document.getElementById("alert").innerText = d.alert;
        document.getElementById("timer").innerText = "0";

        speechSynthesis.cancel();
        speak(d.alertVoice);

    } else {
        document.getElementById("status").innerText = d.noAnswer;
        index++;
        nextTimer = setTimeout(showQuestion, 1000);
    }
}


function restart() {

    clearInterval(timer);
    clearInterval(nextTimer);
    clearTimeout(nextTimer);
    speechSynthesis.cancel();

    index = 0;
    active = false;

    updateLanguage();
    showQuestion();
}


function drawGraph(values) {

    const canvas = document.getElementById("eegGraph");
    const ctx = canvas.getContext("2d");

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (values.length < 2) return;

    const min = Math.min(...values);
    const max = Math.max(...values);
    const range = Math.max(max - min, 1);

    ctx.beginPath();
    ctx.strokeStyle = "#35d0ff";
    ctx.lineWidth = 2;

    values.forEach((v, i) => {

        const x = i * canvas.width / (values.length - 1);

        const y = canvas.height -
            ((v - min) / range) * (canvas.height - 20) - 10;

        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    });

    ctx.stroke();
}


async function updateEEG() {

    try {
        const response = await fetch("/api/signal");
        const d = await response.json();

        const connected =
            d.connected &&
            (Date.now() / 1000 - d.last_update < 3);

        const connection = document.getElementById("connection");

        connection.innerText =
            connected ? "Connected" : "Disconnected";

        connection.className =
            connected ? "connected" : "disconnected";

        document.getElementById("ch1").innerText = d.ch1;
        document.getElementById("ch2").innerText = d.ch2;

        document.getElementById("signalStatus").innerText =
            connected ? "Receiving raw signal" : "No signal";

        drawGraph(d.history || []);

    } catch (e) {
        document.getElementById("connection").innerText =
            "Disconnected";
    }
}


setInterval(updateEEG, 200);

speechSynthesis.getVoices();
speechSynthesis.onvoiceschanged = () => {
    speechSynthesis.getVoices();
};

updateLanguage();
showQuestion();

</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(PAGE)


@app.route("/api/signal")
def signal():

    connected = (
        latest["connected"]
        and time.time() - latest["last_update"] < 3
    )

    return jsonify({
        "ch1": latest["ch1"],
        "ch2": latest["ch2"],
        "connected": connected,
        "last_update": latest["last_update"],
        "history": list(signal_history)
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
