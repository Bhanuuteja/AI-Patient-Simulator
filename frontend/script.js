// =========================================
// Configuration
// =========================================
const API = "http://127.0.0.1:8000";

// =========================================
// Elements
// =========================================

const scenarioBtn = document.getElementById("generateScenario");
const startBtn = document.getElementById("startCall");
const refreshBtn = document.getElementById("refresh");

const transcriptBox = document.getElementById("transcriptBox");


// =========================================
// Helper
// =========================================

function addMessage(sender, text) {

    const div = document.createElement("div");

    div.className =
        sender === "Patient"
            ? "message patient"
            : "message receptionist";

    div.innerHTML = `
        <strong>${sender}</strong><br><br>
        ${text}
    `;

    transcriptBox.appendChild(div);

    transcriptBox.scrollTop = transcriptBox.scrollHeight;
}


// =========================================
// Load Latest Scenario
// =========================================

async function loadScenario() {

    try {

        const response = await fetch(`${API}/scenario/latest`);

        if (!response.ok)
            return;

        const data = await response.json();

        document.getElementById("scenarioType").innerText =
            data.scenario_type || "-";

        document.getElementById("patientName").innerText =
            data.patient.name;

        document.getElementById("patientAge").innerText =
            data.patient.age;

        document.getElementById("patientGender").innerText =
            data.patient.gender;

        document.getElementById("goal").innerText =
            data.conversation_plan.primary_goal;

        document.getElementById("qaTarget").innerText =
            data.qa_target.failure_to_test;

    }

    catch (err) {

        console.log(err);

    }

}


// =========================================
// Load Transcript
// =========================================

async function loadTranscript() {

    try {

        const response = await fetch(`${API}/transcript/latest`);

        if (!response.ok)
            return;

        const text = await response.text();

        transcriptBox.innerHTML = "";

        const lines = text.split("\n");

        lines.forEach(line => {

            if (line.startsWith("Receptionist:")) {

                addMessage(
                    "Receptionist",
                    line.replace("Receptionist:", "")
                );

            }

            else if (line.startsWith("Patient:")) {

                addMessage(
                    "Patient",
                    line.replace("Patient:", "")
                );

            }

        });

    }

    catch (err) {

        console.log(err);

    }

}


// =========================================
// Load Evaluation
// =========================================

async function loadReport() {

    try {

        const response =
            await fetch(`${API}/report/latest`);

        if (!response.ok)
            return;

        const report = await response.json();

        document.getElementById("score").innerText =
            report.score ?? "--";

        document.getElementById("memoryStatus").innerText =
            report.memory ?? "--";

        document.getElementById("empathyStatus").innerText =
            report.empathy ?? "--";

        document.getElementById("escalationStatus").innerText =
            report.escalation ?? "--";

    }

    catch (err) {

        console.log(err);

    }

}


// =========================================
// Load Calls
// =========================================

async function loadCalls() {

    try {

        const response =
            await fetch(`${API}/calls`);

        if (!response.ok)
            return;

        const calls =
            await response.json();

        const container =
            document.getElementById("callsList");

        container.innerHTML = "";

        calls.forEach(call => {

            const div =
                document.createElement("div");

            div.className = "call-item";

            div.innerHTML = `
                <strong>${call.name}</strong><br>
                ${call.date}
            `;

            container.appendChild(div);

        });

    }

    catch (err) {

        console.log(err);

    }

}


// =========================================
// Generate Scenario
// =========================================

scenarioBtn.onclick = async () => {

    await fetch(`${API}/scenario`, {
        method: "POST"
    });

    loadScenario();

};


// =========================================
// Start Call
// =========================================

startBtn.onclick = async () => {

    await fetch(`${API}/assessment/start`, {
        method: "POST"
    });

};


// =========================================
// Refresh
// =========================================

refreshBtn.onclick = () => {

    loadScenario();

    loadTranscript();

    loadReport();

    loadCalls();

};


// =========================================
// Auto Refresh
// =========================================

setInterval(() => {

    loadTranscript();

    loadReport();

    loadCalls();

}, 3000);


// =========================================
// Initial Load
// =========================================

loadScenario();

loadTranscript();

loadReport();

loadCalls();