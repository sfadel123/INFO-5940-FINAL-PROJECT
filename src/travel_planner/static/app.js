const form = document.querySelector("#trip");
const status = document.querySelector("#status");
const preview = document.querySelector("#preview");
const save = document.querySelector("#save");
const planNote = document.querySelector("#plan-note");
let selected;
let tripRevision = 0;

const tomorrow = new Date();
tomorrow.setDate(tomorrow.getDate() + 1);
const initialDate = [tomorrow.getFullYear(), tomorrow.getMonth() + 1, tomorrow.getDate()]
    .map((part) => String(part).padStart(2, "0")).join("-");
form.elements.start.value = initialDate;
form.elements.end.value = initialDate;

let activePreview;
const progress = document.querySelector("#progress");
const phase = document.querySelector("#phase");
const stopPreview = document.querySelector("#stop-preview");
function announce(text) {
    (progress.hidden ? status : phase).textContent = text;
}
stopPreview.onclick = () => {
    stopPreview.disabled = true;
    activePreview?.abort();
};

async function readPreview(response) {
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = "";
    let requestId;
    try {
        while (true) {
            let value, done;
            try {
                ({value, done} = await reader.read());
            } catch (error) {
                if (error.name === "AbortError") throw error;
                throw new Error("The connection dropped while building your trip. Keep the planner running and retry here without refreshing.");
            }
            if (done) throw new Error("Preview interrupted. Try again.");
            buffer += value;
            const lines = buffer.split("\n");
            buffer = lines.pop();
            for (const line of lines) {
                const event = JSON.parse(line);
                if (!requestId && event.type === "ack" && typeof event.request_id === "string") {
                    requestId = event.request_id;
                    announce("Building your itinerary. This can take a few minutes.");
                    continue;
                }
                if (!requestId || event.request_id !== requestId) throw new Error("Unexpected preview response.");
                if (event.type === "result" && event.plan && event.trip_id && event.version === 0) return event;
                if (typeof event.message !== "string") throw new Error("Invalid preview message.");
                if (event.type === "error") throw new Error(event.message);
                if (event.type !== "phase") throw new Error("Unexpected preview update.");
                announce(event.message + " · Planning can take a few minutes.");
            }
        }
    } finally {
        await reader.cancel().catch(() => {});
    }
}

async function exchange(path, payload, signal) {
    const liveTrip = path === "/sample/trips" && payload?.use_live_sources;
    const stream = liveTrip || path === "/sample/interview/preview";
    if (stream) activePreview = new AbortController();
    let response;
    try {
        response = await fetch(liveTrip ? "/sample/trips/stream" : path, payload === undefined ? undefined : {
            method: "POST",
            signal: stream ? activePreview.signal : signal,
            headers: {"Content-Type": "application/json", "X-Trotters":"1"},
            body: JSON.stringify(payload),
        });
    } catch {
        throw new Error("Could not reach the planner. Check that the local server is running, then try again.");
    }
    if (stream && response.ok) return readPreview(response);
    if (response.status === 503 && !response.headers.get("content-type")?.includes("json"))
        throw new Error("The planner is offline. Restart it and retry here without refreshing.");
    const result = await response.json().catch(() => {
        throw new Error("The planner returned an unexpected response. Try again.");
    });
    if (!response.ok) {
        const detail = result.detail;
        throw new Error(typeof detail === "string" ? detail : detail?.[0]?.msg ?? "Request failed.");
    }
    return result;
}

function showPreview(result, data) {
    selected = result;
    selected.requestId = crypto.randomUUID();
    selected.data = data;
    if (result.plan.activities) {
        editing = selected;
        followup = pendingEdit = undefined;
        newConversation.hidden = false;
    }
    renderPlan();
    save.disabled = false;
    preview.hidden = false;
    status.textContent = selected.plan.assessment?.status || (selected.plan.cached_sources ? "Preview from previously retrieved sources. Check details before booking." : "Your itinerary is ready.");
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (sendMessage.disabled || form.querySelector("button:disabled")) return;

    sendMessage.disabled = confirmInterview.disabled = newConversation.disabled = true;
    const before = {selected, editing, pendingEdit, hidden:preview.hidden};
    const buttons = form.querySelectorAll("button[type=submit]");
    for (const button of buttons) button.disabled = true;
    preview.hidden = true;
    restore.hidden = !lastSaved;
    editing = pendingEdit = undefined;
    selected = undefined;
    status.textContent = "Searching travel sources…";
    const revision = tripRevision;
    const data = new FormData(form);
    try {
        await exchange("/sample/session");
        if (revision !== tripRevision) return;
        const result = await exchange("/sample/trips", {
            destination: data.get("destination"), zone: data.get("zone"),
            start: data.get("start"), end: data.get("end"),
            party_size: Number(data.get("party_size")),
            requested_activities: (data.get("requests") || "").split(",").map(item => item.trim()).filter(Boolean),
            interests: data.get("interests").split(",").map((item) => item.trim()).filter(Boolean),
            mode: data.get("mode"), currency: data.get("currency").toUpperCase(),
            budget_style: data.get("budget_style"),
            total_budget_per_person: data.get("total") || null,
            hard_limit: Boolean(data.get("total")),
            budgets: Object.fromEntries(["activities", "food", "lodging"].filter(k => data.get(k) !== "")
                .map(k => [k, data.get(k)])),
            lodging_booked: data.has("lodging_booked"),
            use_live_sources: true,
        });
        if (revision !== tripRevision) return;
        manualChanged = false;
        panel("planner");
        showPreview(result, data);
    } catch (error) {
        if (revision === tripRevision) {
            ({selected, editing, pendingEdit} = before);
            preview.hidden = before.hidden;
            status.textContent = error.message;
        }
    } finally {
        for (const button of buttons) button.disabled = false;
        sendMessage.disabled = confirmInterview.disabled = newConversation.disabled = false;
    }
});

const interviewForm = document.querySelector("#interview");
const conversation = document.querySelector("#conversation");
const confirmInterview = document.querySelector("#confirm-interview");
const newConversation = document.querySelector("#new-conversation");
const messageInput = interviewForm.elements.message;
const sendMessage = interviewForm.querySelector("button[type=submit]");
const manual = document.querySelector("#manual-trip");
const savedSection = document.querySelector("#saved-trips");
const profilePage = document.querySelector("#profile");
const accountForm = document.querySelector("#account-form");
let saving = false, profileChanged = false, manualChanged = false, loadNumber = 0;
let toastTimer;
new MutationObserver(() => {
    clearTimeout(toastTimer);
    if (status.textContent) toastTimer = setTimeout(() => {status.textContent = "";}, 6500);
}).observe(status, {childList:true});

function dirty() {
    return Boolean(profileChanged || manualChanged || pendingEdit || messageInput.value.trim() ||
        selected?.token || (selected && !selected.version) || (interviewDraft && !editing));
}
function canLeave() {
    return !dirty() || window.confirm("Leave and discard unsaved changes?");
}
window.addEventListener("beforeunload", event => {
    if (dirty() || saving) {event.preventDefault(); event.returnValue = "";}
});
function available() {
    if (saving || sendMessage.disabled || !progress.hidden || dictate.classList.contains("recording")) {
        status.textContent = "Finish the current request or recording first.";
        return false;
    }
    return true;
}
function panel(name) {
    if (profileChanged && name !== "profile" && !confirm("Discard unsaved profile changes?")) return false;
    if (manualChanged && name !== "manual" && !confirm("Discard manual entry changes?")) return false;
    if (name !== "manual" && manualChanged) { form.reset(); manualChanged=false; }
    if (name !== "profile") {
        profileChanged=false;
        accountForm.reset();
        document.querySelector("#delete-form").reset();
    }
    loadNumber++;
    document.body.dataset.page = name;
    manual.hidden = name !== "manual";
    manual.open = !manual.hidden;
    savedSection.hidden = name !== "trips";
    profilePage.hidden = name !== "profile";
    window.scrollTo(0,0);
    if (name === "planner") {
        messageInput.focus({preventScroll:true});
        window.dispatchEvent(new Event("resize"));
    } else (name === "manual" ? form.elements.destination : (name === "trips" ? savedSection : profilePage).querySelector("h1")).focus();
    return true;
}
document.querySelectorAll(".return-trip").forEach(b => b.onclick = () => available() && panel("planner"));
document.querySelector("#manual-toggle").onclick = () => available() && panel("manual");
document.querySelector("#my-trips").onclick = () => {
    if (available() && panel("trips")) refreshTrips();
};
document.querySelector("#profile-toggle").onclick = () => {
    if (available() && profilePage.hidden && panel("profile")) loadProfile();
};
document.querySelector(".brand").onclick = e => {e.preventDefault(); newConversation.click();};
document.querySelector("#plan-new").onclick = () => newConversation.click();
document.querySelector("#ideas").onclick = event => {
    const chip = event.target.closest("button");
    if (!chip) return;
    messageInput.value = [messageInput.value.trim(), chip.textContent].filter(Boolean).join(". ");
    messageInput.focus();
};
messageInput.onkeydown = event => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        if (!sendMessage.disabled) interviewForm.requestSubmit();
    }
};
function showChat(active) {
    document.body.classList.toggle("chatting", active);
    messageInput.placeholder = active && editing?.plan?.assessment ?
        "Ask a question or change your trip…" : active ? "Message trotters…" : "Plan a five-day trip to Rome with my friends...";
    messageInput.setAttribute("aria-label",active ? "Message trotters" : "Describe your dream trip");
}

let interviewDraft;
const thinking = document.querySelector("#thinking");
const suggestions = document.querySelector("#advisor-actions");
const styleNames = {"budget-conscious": "Budget-conscious", moderate: "Moderate", high: "High budget", flexible: "Flexible"};

function suggestReplies(topic) {
    suggestions.replaceChildren();
    const options = {
        budget: ["Keep it affordable", "Mid-range", "Luxury", "Flexible"],
        interests: ["Local food and neighborhoods", "Art and museums", "Surprise me"],
        basis: ["Per person", "For the whole group"],
        party: ["Solo trip", "Two of us"],
        duration: ["Keep the dates"],
    };
    for (const text of options[topic] ?? []) {
        const choice = historyElement("button", text, suggestions);
        choice.className = "chip lavender";
        choice.type = "button";
        choice.onclick = () => {
            messageInput.value = [messageInput.value.trim(), text].filter(Boolean).join(". ");
            messageInput.focus();
        };
    }
}

function chatLine(speaker, text) {
    showChat(true);
    const line = historyElement("li", "", conversation);
    line.dataset.speaker = speaker;
    historyElement("strong", speaker === "You" ? "You" : "trotters", line);
    historyElement("span", text, line);
    conversation.scrollTop = conversation.scrollHeight;
}

function showTripSummary(summary) {
    // Each review is an immutable chat message. Only the current draft has controls.
    const line = document.createElement("li");
    line.dataset.speaker = "Planner";
    line.className = "trip-review";
    if (summary.compact) {
        line.classList.add("compact-review");
        const f = summary.essentials;
        const money = n => new Intl.NumberFormat("en-US",{style:"currency",currency:f.currency,
            currencyDisplay:"symbol",minimumFractionDigits:0,
            maximumFractionDigits:6}).format(n);
        const dates = [...new Set([f.start,f.end])].map(d=>pretty(d,{month:"long",day:"numeric",year:"numeric"})).join(" – ");
        const people = f.adults!=null && f.children!=null ?
            [f.adults && f.adults+(f.adults===1?" adult":" adults"),f.children && f.children+(f.children===1?" child":" children")].filter(Boolean).join(", ") :
            f.party_size+(f.party_size===1?" traveler":" travelers");
        if (summary.answer) historyElement("p",summary.answer,line);
        historyElement("h3","Your trip to "+summary.title,line);
        const basis = f.basis==="group"?" for the group":" per person";
        historyElement("p",[dates,people,(f.hard_limit?"Strict limit of ":f.approximate?"About ":"")+money(summary.total)+basis].join(" · "),line).className="trip-essentials";
        if (f.group_description) historyElement("p",f.group_description,line);
        if (f.party_size>1) historyElement("p",f.basis==="group" ?
            money(summary.total/f.party_size)+" per person on average" :
            money(summary.total*f.party_size)+" for the group",line);
        historyElement("p",summary.description,line);
        for (const text of summary.constraints) historyElement("p",text,line).className="important";
        const split=["activities","food","lodging"].filter(k=>Number(f[k])>0 || k!=="lodging")
            .map(k=>money(f[k])+" "+k).join(" · ");
        historyElement("p","Proposed split"+basis+" · "+split,line).className="trip-split";
        if (f.party_size>1) {
            const group=f.basis==="group";
            historyElement("p",(group?"Per person":"For the group")+" · "+["activities","food","lodging"]
                .map(k=>money(group?f[k]/f.party_size:f[k]*f.party_size)+" "+k).join(" · "),line).className="trip-split";
        }
        historyElement("p",summary.question,line);
        const detail=historyElement("details","",line);
        historyElement("summary","View details",detail);
        const list=historyElement("dl","",detail);
        for(const [label,value] of summary.rows) {
            historyElement("dt",label,list);
            historyElement("dd",value,list);
        }
        document.querySelector("#make-changes").hidden=true;
        line.append(buildActions,detail);
        conversation.append(line);
        conversation.scrollTop=conversation.scrollHeight;
        return;
    }
    const city = interviewDraft.facts?.destination || "";
    if (/^(rome|roma)(, (italy|italia))?$/i.test(city.trim())) {
        const image = historyElement("img", "", line);
        image.alt = "";
        image.src = "/static/brand/rome-hero.png";
    }
    historyElement("strong", "Your trip", line);
    historyElement("h3", summary.title, line);
    const facts = document.createElement("dl");
    for (const [label, value] of summary.rows) {
        if (label === "About your trip" && summary.rows.some(([key, text]) =>
            key === "Travel style" && text === value)) continue;
        const group = historyElement("div", "", facts);
        historyElement("dt", label, group);
        historyElement("dd", value, group);
    }
    line.append(facts);
    historyElement("p", summary.question, line);
    line.append(buildActions);
    conversation.append(line);
    // Start at the heading even when the review exceeds the chat viewport.
    requestAnimationFrame(() => { conversation.scrollTop = line.offsetTop; });
}

interviewForm.addEventListener("submit", async event => {
    event.preventDefault();
    const message = messageInput.value.trim();
    if (saving || !message || sendMessage.disabled || !progress.hidden) return;
    const limit = editing ? 2000 : 2500;
    if (message.length>limit) {
        voiceStatus.textContent = "All text retained. Send up to "+limit+" characters at a time.";
        return;
    }
    sendMessage.disabled = confirmInterview.disabled = newConversation.disabled = true;
    if (!conversation.childElementCount) {
        manual.hidden = savedSection.hidden = true;
        window.scrollTo(0,0);
    }
    chatLine("You", message);
    suggestReplies();
    thinking.hidden = false;
    messageInput.value = "";
    try {
        await exchange("/sample/session");
        const source = editing;
        if (source && !(await editSaved(source, message))) return;
        if (source && source !== editing) return;
        interviewDraft = await exchange("/sample/interview", {
            message, draft_id: source?.version ? null : interviewDraft?.draft_id ?? null,
            ...(source?.version ? {saved_trip_id: source.trip_id, saved_version: source.version} : {}),
        });
        if (source) {
            editing = undefined;
            chatLine("Planner", source.version
                ? "Your original itinerary stays saved. Rebuilding can change stops and times."
                : "Your current plan is still below. Rebuilding can change stops and times.");
        }
        if (interviewDraft.summary?.note) chatLine("Planner", interviewDraft.summary.note);
        if (interviewDraft.summary) showTripSummary(interviewDraft.summary);
        else chatLine("Planner", interviewDraft.message);
        suggestReplies(interviewDraft.topic);
        confirmInterview.hidden = !interviewDraft.ready;
        newConversation.hidden = false;
        thinking.hidden = true;
        if (interviewDraft.action === "preview") await buildInterview();
    } catch (error) {
        chatLine("Planner", document.body.dataset.planner !== 'agent' && editing && /overlap|thirty-minute buffer/i.test(error.message)
            ? "That time conflicts with another stop. I left your plan unchanged. Try moving the stop to a different day."
            : error.message);
        confirmInterview.hidden = true;
        newConversation.hidden = false;
        if (!messageInput.value) messageInput.value = message;
    } finally {
        thinking.hidden = true;
        sendMessage.disabled = confirmInterview.disabled = newConversation.disabled = false;
    }
});

const autoMap = document.body.dataset.planner==="coordinated";
if (autoMap) document.querySelector("#preload-venues")?.closest("label").remove();
const buildActions = document.querySelector("#build-actions");
new MutationObserver(() => { buildActions.hidden = confirmInterview.hidden; })
    .observe(confirmInterview,{attributes:true,attributeFilter:["hidden"]});
document.querySelector("#make-changes").onclick = () => {
    chatLine("Planner", "Of course! What would you like to change?");
    messageInput.focus();
};
confirmInterview.addEventListener("click", buildInterview);

async function buildInterview() {
    if (!interviewDraft?.ready || !progress.hidden || form.querySelector("button:disabled")) return;
    suggestReplies();
    const manualButtons = form.querySelectorAll("button[type=submit]");
    for (const button of manualButtons) button.disabled = true;
    sendMessage.disabled = confirmInterview.disabled = newConversation.disabled = true;
    activePreview?.abort();
    const revision = ++tripRevision;
    const previous = {selected, editing, pendingEdit, hidden:preview.hidden};
    progress.hidden = false;
    stopPreview.disabled = false;
    phase.textContent = "Preparing your itinerary…";
    status.textContent = "";
    savedSection.inert = manual.inert = restore.inert = preview.inert = true;
    window.scrollTo(0,0);
    try {
        const result = await exchange("/sample/interview/preview", {draft_id: interviewDraft.draft_id});
        if (revision !== tripRevision) return;
        const {start, end} = interviewDraft.facts;
        const consent = document.querySelector("#preload-venues");
        if (consent?.checked && result.trip_id && result.plan.activities) lookupPermissions.add(result.trip_id);
        if (consent) consent.checked=false;
        showPreview(result, new Map([["start", start], ["end", end], ["destination", interviewDraft.facts.destination], ["party_size", interviewDraft.facts.party_size]]));
        const missing=result.plan.unmatched_requests || [];
        const checks=result.plan.day_review?.final_schedule;
        const concerns=checks && (checks.duplicates || checks.empty_days || checks.outstanding);
        chatLine("Planner", result.plan.day_review?.interrupted ? result.plan.research_notice : autoMap && !missing.length && concerns ? "I made a partial itinerary. Some visits or gaps still need review. You can ask me to revise it." : autoMap && missing.length ? "I couldn’t confirm coverage for "+missing.join(", ")+". You can ask me to look again." : result.plan.assessment ? [result.plan.assessment.status,...result.plan.assessment.issues,"Keep chatting to change your trip. Save whenever you’re ready."].join(" · ") : "Your itinerary is ready. Want a slower pace or a different activity? Tell me here and we can adjust it.");
        confirmInterview.hidden = true;
    } catch (error) {
        if (revision !== tripRevision) return;
        ({selected, editing, pendingEdit} = previous);
        preview.hidden = previous.hidden;
        chatLine("Planner", activePreview?.signal.aborted ?
            "Planning stopped. Your preferences are here when you’re ready to try again." : error.message);
        confirmInterview.hidden = false;
    } finally {
        progress.hidden = true;
        savedSection.inert = manual.inert = restore.inert = preview.inert = false;
        thinking.hidden = true;
        sendMessage.disabled = confirmInterview.disabled = newConversation.disabled = false;
        for (const button of manualButtons) button.disabled = false;
    }
}

newConversation.addEventListener("click", () => {
    if (available() && canLeave()) resetPlanner();
});
function resetPlanner() {
    if (!autoMap) document.querySelector("#preload-venues").checked=false;
    if (manualChanged) form.reset();
    manualChanged = profileChanged = false;
    panel("planner");
    rememberTrip(null);
    lastSaved = pendingEdit = followup = undefined;
    restore.hidden = true;
    board?.dispose?.();
    board = null;
    if (selected || editing) {
        preview.hidden = true;
        selected = editing = pendingEdit = undefined;
        restore.hidden = !lastSaved;
        status.textContent = "";
    }
    interviewDraft = undefined;
    messageInput.value = "";
    interviewForm.before(buildActions);
    conversation.replaceChildren();
    window.scrollTo(0,0);
    showChat(false);
    manual.hidden = savedSection.hidden = true;
    status.textContent = "";
    suggestReplies();
    confirmInterview.hidden = newConversation.hidden = true;
    messageInput.focus();
}

const SpeechRecognition = window.SpeechRecognition ?? window.webkitSpeechRecognition;
const dictate = document.querySelector("#dictate");
function setListening(active) {
    dictate.classList.toggle("recording",active);
    dictate.title = dictate.querySelector("span").textContent = active ? "Stop microphone" : "Use microphone";
}
setListening(false);
const voiceStatus = document.querySelector("#voice-status");
async function enableLocalVoice() {
    const notice = document.querySelector("#voice-notice");
    const meter = document.querySelector("#voice-level");
    const file = document.querySelector("#voice-file");
    let current;
    function release(s) {
        s.stream?.getTracks().forEach(track => track.stop());
        s.node?.disconnect();
        if (s.context && s.context.state !== "closed") s.context.close().catch(()=>{});
        meter.hidden = true;
    }
    function finish(s, error) {
        if (current !== s) return;
        current = undefined;
        release(s);
        setListening(false);
        newConversation.disabled = dictate.disabled = file.disabled = sendMessage.disabled = confirmInterview.disabled = false;
        const limit = editing ? 2000 : 2500;
        voiceStatus.textContent = error || (!s.heard ? "No speech detected. Check the microphone and try again." :
            messageInput.value.length > limit ? "Transcript preserved. Send in sections of up to "+limit+" characters." :
            "Review or edit the transcript before sending.");
    }
    function begin() {
        if (current || sendMessage.disabled) return;
        newConversation.disabled = dictate.disabled = file.disabled = sendMessage.disabled = confirmInterview.disabled = true;
        current = {chain:exchange("/sample/session"), queued:0, heard:false, draft:interviewDraft};
        const s = current;
        s.chain.catch(()=>finish(s,"Couldn’t start a local session. Check the planner."));
        return s;
    }
    function submitAudio(s, samples, rate) {
        if (!samples.length || current !== s) return;
        if (++s.queued > 8) {
            finish(s,"Transcription fell behind. Recording stopped. Only the text shown was processed.");
            return;
        }
        s.chain = s.chain.then(async () => {
            if (current !== s) return;
            if (rate !== 16000) {
                const offline = new OfflineAudioContext(1, Math.ceil(samples.length*16000/rate),16000);
                const source = offline.createBufferSource();
                source.buffer = offline.createBuffer(1,samples.length,rate);
                source.buffer.copyToChannel(samples,0);
                source.connect(offline.destination);
                source.start();
                samples = (await offline.startRendering()).getChannelData(0);
            }
            const pcm = new Int16Array(Math.max(8000,samples.length));
            for (let i=0;i<samples.length;i++) pcm[i] = Math.max(-1,Math.min(1,samples[i]))*32767;
            if (current !== s) return;
            const response = await fetch("/sample/voice",{method:"POST",headers:{"Content-Type":"audio/pcm"},body:pcm});
            const result = await response.json();
            if (current !== s) return;
            s.queued--;
            if (response.status===422 && result.detail?.startsWith("No speech")) return;
            if (!response.ok) throw Error(result.detail || "Couldn’t transcribe that section.");
            if (s.draft !== interviewDraft) return finish(s,"Conversation changed. Dictation stopped.");
            s.heard = true;
            messageInput.value = [messageInput.value.trim(), result.text].filter(Boolean).join(" ");
            messageInput.scrollTop = messageInput.scrollHeight;
        }).catch(error=>finish(s,error.message+" Some speech may be missing. Review the text."));
    }
    async function drain(s) {
        if (current !== s || s.draining) return;
        s.draining = true;
        release(s);
        dictate.disabled = true;
        voiceStatus.textContent = "Finishing local transcription…";
        await s.chain;
        if (current === s) { finish(s); messageInput.focus(); }
    }
    file.onchange = async () => {
        const clip = file.files[0];
        file.value = "";
        if (!clip) return;
        const s = begin();
        if (!s) return;
        try {
            if (clip.size > 10000000) throw Error("Choose a file under 10 MB.");
            voiceStatus.textContent = "Transcribing locally…";
            const audio = await new OfflineAudioContext(1,1,16000).decodeAudioData(await clip.arrayBuffer());
            for (let i=0; i<audio.length && current===s; i+=384000) {
                submitAudio(s,audio.getChannelData(0).subarray(i,i+384000),16000);
                await s.chain;
            }
            drain(s);
        } catch(error) { finish(s,error.message); }
    };
    document.querySelector("#voice-file-label").hidden = notice.hidden = false;
    notice.textContent = "English dictation runs locally. Speak until you press Stop, then review your message.";
    if (!navigator.mediaDevices?.getUserMedia || !window.AudioContext) {
        dictate.hidden = true;
        voiceStatus.textContent = "Choose an audio clip or type your message.";
        return;
    }
    // Capture continuously. Prefer a pause for each cut, even under main-thread load.
    const processor = `class Dictation extends AudioWorkletProcessor {
        constructor() {
            super();
            this.data = new Float32Array(sampleRate*24);
            this.n = this.quiet = 0;
            this.port.onmessage = () => {this.flush(); this.done=true; this.port.postMessage({done:true});};
        }
        flush() {
            if (this.n) this.port.postMessage({samples:this.data.slice(0,this.n)});
            this.n = this.quiet = 0;
        }
        process(inputs) {
            if (this.done) return false;
            const data = inputs[0][0];
            if (!data) return true;
            let peak=0;
            for (const v of data) {
                peak=Math.max(peak,Math.abs(v));
                this.data[this.n++]=v;
                if (this.n===this.data.length) this.flush();
            }
            this.quiet=peak<0.012 ? this.quiet+data.length : 0;
            if (this.n>=sampleRate*6 && this.quiet>sampleRate*.35) this.flush();
            if (currentFrame%2048===0) this.port.postMessage({peak});
            return true;
        }
    }
    registerProcessor("dictation",Dictation);`;
    dictate.hidden = false;
    dictate.onclick = async () => {
        if (current) {
            dictate.disabled = true;
            current.node.port.postMessage("stop");
            return;
        }
        const s = begin();
        if (!s) return;
        voiceStatus.textContent = "Waiting for microphone access…";
        try {
            const ctx = s.context = new AudioContext();
            await ctx.resume();
            const url=URL.createObjectURL(new Blob([processor],{type:"text/javascript"}));
            try { await ctx.audioWorklet.addModule(url); } finally { URL.revokeObjectURL(url); }
            if (current!==s) return;
            s.stream = await navigator.mediaDevices.getUserMedia({audio:{channelCount:1}});
            if (current!==s) return release(s);
            const node=s.node=new AudioWorkletNode(ctx,"dictation");
            node.port.onmessage = ({data})=>{
                if (current!==s) return;
                if (data.done) drain(s);
                else if (data.samples) submitAudio(s,data.samples,ctx.sampleRate);
                else meter.value = Math.min(1,data.peak*4);
            };
            node.onprocessorerror=()=>finish(s,"Audio capture interrupted. Check the transcript.");
            s.stream.getAudioTracks()[0].onended=()=>node.port.postMessage("stop");
            ctx.createMediaStreamSource(s.stream).connect(node);
            node.connect(ctx.destination);
            meter.hidden = dictate.disabled = false;
            setListening(true);
            voiceStatus.textContent = "Listening… Pause whenever you like. Press Stop when finished.";
        } catch(error) {
            finish(s,error.name==="NotAllowedError" ? "Allow microphone access in your browser settings." :
                "Couldn’t start recording. Try a clip or type your message.");
        }
    };
    const cancel=()=>{if(current) finish(current," ");};
    window.addEventListener("pagehide",cancel);
    newConversation.addEventListener("click",cancel);
}
const localVoice = await fetch("/sample/voice").then(r => r.json()).catch(() => ({}));
if (localVoice.ready && window.OfflineAudioContext) {
    await enableLocalVoice();
} else if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.lang = "en-US";
    recognition.interimResults = false;
    dictate.hidden = document.querySelector("#voice-notice").hidden = false;
    let listening = false;
    recognition.onstart = () => {
        listening = true;
        setListening(true);
        voiceStatus.textContent = "Listening…";
    };
    recognition.onend = () => {
        listening = false;
        setListening(false);
        if (voiceStatus.textContent === "Listening…") voiceStatus.textContent = "You can type your message.";
    };
    recognition.onresult = event => {
        const transcript = event.results[0][0].transcript;
        messageInput.value = [messageInput.value.trim(), transcript].filter(Boolean).join(" ");
        voiceStatus.textContent = "Review or edit the transcript before sending.";
        messageInput.focus();
    };
    recognition.onerror = event => {
        const errors = {
            "not-allowed": "Microphone access was denied. Check the browser’s microphone permission for this page.",
            "service-not-allowed": "This browser does not allow its speech recognition service on this page.",
            "audio-capture": "The browser couldn’t access a microphone. Check your input device.",
            network: "The browser couldn’t reach its speech recognition service.",
            "no-speech": "No speech was detected.",
            aborted: "Dictation stopped.",
        };
        voiceStatus.textContent = (errors[event.error] ?? "The browser couldn’t start dictation.") +
            " You can type your message.";
    };
    dictate.onclick = () => {
        try {
            if (listening) recognition.stop();
            else recognition.start();
        } catch {
            voiceStatus.textContent = "The browser couldn’t start dictation. You can type your message.";
        }
    };
} else {
    voiceStatus.textContent = "This browser does not offer dictation on this page. You can type your message.";
}

form.addEventListener("input", () => {
    // Editing the optional form must not destroy an unsaved chat preview.
    if (sendMessage.disabled) return;
    manualChanged = true;
});

save.addEventListener("click", async () => {
    if (!selected || saving || selected.proposed || sendMessage.disabled) return;
    saving = true;
    save.disabled = true;
    const candidate = selected;
    try {
        const saved = await exchange(`/sample/trips/${candidate.trip_id}/` + (candidate.token ? "save-draft" : "accept"), candidate.token ? {
            request_id: candidate.requestId, expected_version: candidate.version, token: candidate.token,
            lodging_index: document.querySelector('input[name="stay"]:checked') ?
                Number(document.querySelector('input[name="stay"]:checked').value) : null
        } : {
            request_id: candidate.requestId,
            expected_version: candidate.version,
            lodging_index: document.querySelector('input[name="stay"]:checked') ?
                Number(document.querySelector('input[name="stay"]:checked').value) : null,
        });
        if (selected !== candidate) return;
        delete candidate.token;
        delete candidate.original;
        candidate.version = saved.version;
        candidate.plan = saved.plan;
        lastSaved = candidate;
        renderPlan();
        if (candidate.plan.activities) startEditing(candidate);
        rememberTrip(candidate);
        status.textContent = "Trip saved to My trips.";
    } catch (error) {
        if (selected !== candidate) return;
        status.textContent = error.message;
        save.disabled = false;
    } finally { saving = false; }
});

const restore = document.querySelector("#restore");
let lastSaved, editing, pendingEdit, followup;

function startEditing(trip) {
    pendingEdit = undefined;
    followup = undefined;
    editing = trip;
    interviewDraft = undefined;
    suggestReplies();
    confirmInterview.hidden = true;
    newConversation.hidden = false;
    const name = trip.destination || trip.data.get("destination") || "your trip";
    if (!autoMap) chatLine("Planner", "You’re editing " + name + " (" + trip.data.get("start") + " to " +
        trip.data.get("end") + "). What would you like to change? You can move a stop, adjust your activity budget or tell me how you’d like to change the trip.");
    messageInput.focus();
    messageInput.scrollIntoView({block: "center"});
}

async function editSaved(trip, message) {
    if (autoMap || document.body.dataset.planner === "agent") {
        const result = await exchange("/sample/trips/"+encodeURIComponent(trip.trip_id)+"/draft", {
            request_id:crypto.randomUUID(), expected_version:trip.version,
            token:trip.token, message, focus:trip.focus
        });
        if (editing !== trip) return;
        if (autoMap && result.replan) return true;
        if (result.plan) {
            selected = editing = {...trip,...result,original:trip.proposed ? trip.original : trip,proposed:true,
                data:new Map([...trip.data,...Object.entries(result.plan.trip_fields || {})]),
                requestId:crypto.randomUUID()};
            renderPlan();
            save.disabled = false;
            status.textContent = "Review this proposal or keep chatting.";
        }
        chatLine("Planner",result.message);
        return;
    }
    const path = "/sample/trips/" + encodeURIComponent(trip.trip_id) + "/";
    const answer = message.toLowerCase().trim().replace(/[.!]+$/, "");
    const pending = pendingEdit;
    const question = followup;
    pendingEdit = followup = undefined;
    const working = trip.token || !trip.version;
    if (working && /^(save|save it|save changes|accept and save|save the trip)$/.test(answer)) {
        save.click();
        return;
    }
    if (working && /^(discard|discard changes|cancel changes)$/.test(answer)) {
        if (trip.original) {
            selected = editing = trip.original;
            save.disabled = Boolean(selected.version);
            renderPlan();
            chatLine("Planner", "I restored the previous itinerary.");
        } else chatLine("Planner", "The original draft is still here.");
        return;
    }
    if (!pending && !question && !trip.token && (trip.version || interviewDraft?.draft_id)
        && !/\b(stop|swap|move|reschedule|activity budget|activities budget|choose|save|discard)\b/.test(answer)
        && /\b(budget|ac+om+odations?|lodging|hotels?|apartments?|hostels?|staying|people|travell?ers|party|dietary|accessibility|interests|make changes)\b|[$€£]/.test(answer)) return true;
    // Standalone preference changes reuse the active interview. Keep targeted edits on the stop API.
    if (!pending && !trip.token && (trip.version || interviewDraft?.draft_id)
        && !/\b(stop|replace|swap|move|cheaper|alternative|shift|reschedule|budget|save|discard|cancel|choose)\b/.test(answer)
        && /\b(?:we|i) (?:also |now )?(?:love|like|prefer|want to eat|want to try|would like to eat|don.t want)|\b(?:food preferences?|dietary preferences?)\b/.test(answer)) return true;
    if (!pending && (working || /repeat|revisit|visit stop|remove|delete|drop|skip|take out|\badd\b|replace|move|shift|reschedule|cheaper|affordable|alternative|choose|rain|indoor|authentic|later|more activities|too far|don.t like|different|swap|add .*activity|change (?:stop|the restaurant)/.test(answer))) {
        if (trip.options && /^choose /.test(answer)) {
            const pick = trip.options.find(name => answer.includes(name.toLowerCase()));
            if (!pick) return chatLine("Planner","Which of the listed places would you like?");
            const index = trip.plan.activities.findIndex(a => a.event_uid === trip.focus);
            const stop=trip.plan.activities[index];
            message = autoMap && stop ? "Replace "+stop.title+" on "+stop.starts_at.slice(0,10)+" with "+pick :
                "Replace stop " + (index+1) + " with " + pick;
        }
        const result = await exchange(path+"draft", {request_id:crypto.randomUUID(),expected_version:trip.version,
            token:trip.token, message, focus:trip.focus});
        if (editing !== trip) return;
        trip.options = result.alternatives;
        if (result.focus) trip.focus = result.focus;
        if (result.plan) {
            selected = editing = {...trip, ...result, original:trip.original || trip, requestId:crypto.randomUUID()};
            renderPlan();
            save.disabled = false;
            status.textContent = "Unsaved changes · Save when you’re ready or say “discard changes”.";
        }
        chatLine("Planner",result.message);
        return;
    }
    if (/^(no|no thanks|cancel|discard|never mind|nevermind|leave it|keep it as is)$/.test(answer)) {
        chatLine("Planner", "I’ve left your saved plan unchanged.");
        return;
    }
    if (/^(yes|yes please|yes, please|confirm|confirm change|save|save it|save changes|apply|apply it|go ahead|looks good|that looks good|do it)$/.test(answer)) {
        if (!pending) {
            chatLine("Planner", "There’s no change waiting to be saved. What would you like to adjust?");
            return;
        }
        const updated = await exchange(path + pending.kind + "-confirm", pending.command);
        Object.assign(trip, updated);
        if (trip !== editing) return;
        renderPlan();
        chatLine("Planner", "Saved. " + pending.summary);
        status.textContent = "Saved itinerary updated.";
        return;
    }
    const command = {request_id: crypto.randomUUID(), expected_version: trip.version};
    if (question?.followup === "budget" && /^(?:(?:make it|actually|about) )?(?:[a-z]{3} ?|[$€£])?\d[\d,.]*(?: (?:per person|each|pp|usd|eur|gbp|dollars|euros))?[.!]?$/i.test(answer)) {
        message = "Activity budget " + answer;
    } else if (question?.followup === "date" && !/\b(move|shift|reschedule|budget|spend|change)\b/.test(answer)) {
        message = "Move " + question.title + " to " + answer.replace(/^(?:on |to )/, "");
    }
    const result = await exchange(path + "chat-preview", {...command, message});
    if (result.replan) return true;
    followup = result.followup ? result : undefined;
    if (trip !== editing) return;
    if (result.message) return chatLine("Planner", result.message);
    let summary, note = "";
    if (result.kind === "move") {
        const start = result.move.starts_at;
        const hour = Number(start.slice(11, 13));
        summary = result.move.title + " would move to " + start.slice(0, 10) + " at " +
            (hour % 12 || 12) + start.slice(13, 16) + (hour < 12 ? " AM" : " PM") + " local time.";
        note = " Check opening hours before visiting.";
    } else {
        summary = "The activity budget would be " + result.currency + " " + result.budget_per_person + " per person.";
        if (result.known_subtotal !== null) note += " Known group admission costs total USD " + result.known_subtotal + ".";
        if (result.limit === "exceeds") note += " Known costs exceed this cap.";
        if (result.unknown_count) note += " Unverified prices for " + result.unknown_count + " stops are excluded.";
    }
    pendingEdit = {kind: result.kind, command, summary: summary.replace(" would move to ", " is scheduled for ").replace(" would be ", " is ")};
    chatLine("Planner", summary + note + " Should I save this change? Reply yes or cancel.");
}

// Shared by trip previews and saved itineraries. The surrounding layout is independent.
function stopIntroduction(parent, intro) {
    if (!intro) return;
    const block = historyElement("div", "", parent);
    block.className = "stop-intro";
    const photo = intro.photo;
    const picture = historyElement("img", "", block);
    picture.alt = (intro.example ? "Example photo of " : "") + photo.title;
    picture.loading = "lazy";
    picture.decoding = "async";
    picture.addEventListener("error", () => {
        picture.remove();
        block.classList.add("text-only");
        credits.remove();
    }, {once: true});
    picture.src = "/static/photos/" + encodeURIComponent(photo.file);
    const copy = historyElement("div", "", block);
    historyElement("p", intro.description, copy);
    const link = (parent, label, href) => {
        const a = historyElement("a", label, parent);
        a.href = href;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
    };
    if (intro.reference) link(copy, "About this place", intro.reference);
    const credits = historyElement("details", "", copy);
    const caption = intro.example ? "Example photo · " + photo.title : "Photo · " + photo.title;
    historyElement("summary", caption, credits);
    link(credits, photo.author + " · Wikimedia Commons", photo.url);
    credits.append(" · ");
    if (photo.licenseUrl) link(credits, photo.license, photo.licenseUrl);
    else credits.append(photo.license);
}

function renderPlan() {
    document.querySelector("#ws-scroll").append(document.querySelector("#cost-summary"));
    const data = selected.data;
    const formatBand = (currency, values) =>
        values?.length ? currency + " " + [...new Set(values)].join("–") : "Unknown";
    const activities = document.querySelector("#activities");
    activities.replaceChildren();
    let previousDate;
    const localClock = value => {
        const hour = Number(value.slice(11, 13));
        return (hour % 12 || 12) + ":" + value.slice(14, 16) + (hour < 12 ? " AM" : " PM");
    };
    // Split only the remaining category budget. These are spending limits, never venue prices.
    const allowances = {};
    for (const category of ["activities", "food"]) {
        const rows = (selected.plan.activities ?? []).filter(item => item.category === category);
        const unknown = rows.filter(item => item.per_person_estimate == null && !item.assumed_usd_per_person && !item.range_upper_per_person);
        const cap = Number(selected.plan.budget_totals?.[category]?.per_person);
        if (!unknown.length || !Number.isFinite(cap)) continue;
        const spent = rows.reduce((sum, item) => sum + Math.round(Number(item.per_person_estimate ?? item.assumed_usd_per_person ?? item.range_upper_per_person ?? 0) * 100), 0);
        allowances[category] = Math.max(0, Math.floor((Math.round(cap * 100) - spent) / unknown.length)) / 100;
    }
    for (const activity of selected.plan.activities ?? [selected.plan]) {
        const row = document.createElement("li");
        const date = activity.starts_at.slice(0, 10);
        if (previousDate !== date) {
            const heading = document.createElement("h3");
            heading.textContent = new Date(date + "T12:00:00").toLocaleDateString("en-US",
                {weekday: "long", month: "long", day: "numeric", year: "numeric"});
            row.append(heading);
            previousDate = date;
        }
        const number = activities.children.length + 1;
        row.id = "stop-" + number;
        row.tabIndex = -1;
        row.dataset.category = activity.category || "activities";
        const range = localClock(activity.starts_at) + (activity.ends_at ? " – " + localClock(activity.ends_at) : "");
        const heading = historyElement("strong", range + " · " + (activity.slot ? activity.slot + " · " : "") + activity.title, row);
        if (selected.plan.activities) {
            const focus = historyElement("button", heading.textContent, row);
            heading.replaceWith(focus);
            focus.className = "stop-title";
            focus.title = "Use this stop as context for your next message";
            focus.onclick = () => {
                selected.focus = activity.event_uid;
                messageInput.placeholder = "Ask about " + activity.title + "…";
                messageInput.focus();
            };
        }
        stopIntroduction(row, activity.intro);
        if (activity.context_note) historyElement("p", activity.context_note, row);
        if (activity.matched_requests?.length) {
            historyElement("div", "Matches your request for " + activity.matched_requests.join(", "), row);
        }
        if (activity.listed_by) historyElement("div", "Listed by " + activity.listed_by + (activity.on_request ? " · On request" : ""), row);
        if (activity.lesson) historyElement("div", "Suggested visit · Confirm the class time and availability with the provider.", row);
        const reasons = (activity.fit_reasons || []).filter(reason => reason !== "Requested experience");
        if (reasons.length) historyElement("div", reasons.join(" · "), row);
        const share = activity.per_person_estimate == null ? "" :
            selected.plan.currency + " " + activity.per_person_estimate + " per person · ";
        const estimate = activity.planning_price;
        const comparison = estimate && estimate.kind !== "listed";
        const cost = comparison ?
            formatBand(estimate.currency, estimate.per_person) + " per person · " +
            (estimate.kind.includes("traveler") ? "Estimate using "+estimate.kind : estimate.kind === "main course estimate" ? "Main course only · Drinks and other courses excluded" : estimate.kind === "local special comparison" ? "Comparable local special or sandwich meal · Check the actual menu" : estimate.kind === "street food comparison" ? "Local street food estimate · Menu prices may differ" : estimate.kind === "menu estimate" ? "Menu estimate" : estimate.kind === "meal comparison" ? "Typical local " + activity.slot.toLowerCase() + " · Menu prices may differ" : "Venue guide estimate") :
            activity.activity_cost_usd == null ?
            (activity.original_estimate ? activity.original_estimate + " · Conversion unavailable" : activity.price_range || "Cost unverified") :
            share + "USD " + activity.activity_cost_usd + (selected.plan.activities ? " estimated for the party" : "");
        const duration = activity.duration_minutes ? activity.duration_minutes + " min estimated · " : "";
        const hours = activity.hours_verified ? " · Published hours checked for this day" :
            activity.hours_checked ? " · Fits listed hours · Confirm exceptions" :
            activity.session_times?.length ? " · Listed session · Confirm availability" :
            activity.hours_verified === false ? " · Hours unverified" : "";
        historyElement("div", duration + cost + hours, row);
        if (activity.venue_address) historyElement("div",activity.venue_address,row);
        if (activity.area) historyElement("div", activity.area, row);
        if (activity.hours_caution) historyElement("div", "Check the date · " + activity.hours_caution, row);
        if (comparison) {
            const ref = historyElement("a", "View price source", row);
            for (const url of activity.comparison_sources || []) {
                if (url !== estimate.source) historyLink("Other price reference",url,historyElement("div","",row));
            }
            ref.href = estimate.source;
            ref.target = "_blank";
            ref.rel = "noopener noreferrer";
        }
        const allowance = allowances[activity.category];
        if (activity.per_person_estimate == null && !activity.assumed_usd_per_person && !activity.range_upper_per_person && allowance != null) {
            historyElement("div", allowance > 0 ?
                "Budget allowance · " + selected.plan.currency + " " + allowance.toFixed(2) +
                    " per person · remaining budget split across unpriced stops" :
                "Budget may be exhausted. Check prices before committing.", row);
        }
        for (const [label, quote] of [
            [activity.price_basis || "Published price", activity.price_quote],
            ["Locality evidence", activity.locality_quote],
        ]) {
            if (quote) {
                const detail = document.createElement("div");
                detail.textContent = label + ": “" + quote + "”";
                row.append(detail);
            }
        }
        if (activity.venue_url) historyLink(activity.link_label,activity.venue_url,row);
        if (activity.link_status) historyElement("div",activity.link_status,row).className="page-status";
        if (activity.duration_quote) historyElement("div","Visit guidance · "+activity.duration_quote,row);
        if (activity.source_url) {
            const refs = historyElement("details","",row);
            historyElement("summary","Research sources",refs);
            for (const url of new Set([activity.source_url,activity.duration_source,activity.price_source,activity.planning_price?.source,...(activity.comparison_sources || [])].filter(Boolean))) {
                if (!activity.broken_urls?.includes(url)) historyLink("Research · "+new URL(url).hostname,url,historyElement("div","",refs));
            }
        }
        activities.append(row);
    }
    let coverage = "";
    if (selected.plan.activities) {
        const tripDays = (Date.parse(data.get("end")) - Date.parse(data.get("start"))) / 86400000 + 1;
        const plannedDays = new Set(selected.plan.activities.map((item) => item.starts_at.slice(0, 10))).size;
        if (plannedDays < tripDays) coverage = " Suggestions cover " + plannedDays + " of " + tripDays + " trip days.";
    }
    const summary = document.querySelector("#cost-summary");
    summary.replaceChildren();
    const costs = selected.plan.cost_summary;
    summary.hidden = !costs;
    const currencies = Object.entries(selected.plan.planning_ranges || {});
    if (costs && currencies.length) {
        const count = currencies.reduce((sum, [, values]) => sum + values.total.count, 0);
        const listed = currencies.reduce((sum, [, values]) => sum + values.total.listed, 0);
        const total = selected.plan.activities.length;
        historyElement("h3", (count === total ? "Projected stop costs · " : "Partial spending estimate · ") + count + " of " + total + " stops", summary);
        historyElement("p", listed + " with listed prices or ranges · " + (count - listed) +
            " estimated from guides · " + (total - count) + " excluded", summary);
        for (const [currency, groups] of currencies) {
            const table = document.createElement("table");
            summary.append(table);
            const heading = table.insertRow();
            for (const title of ["Category", "Per person", "Whole group", "Stops"]) historyElement("th", title, heading);
            for (const [key, label] of [["activities", "Experiences"], ["food", "Meals"], ["total", "Subtotal"]]) {
                const group = groups[key];
                if (!group.count) continue;
                const row = table.insertRow();
                historyElement("th", label, row);
                for (const value of [formatBand(currency, group.per_person), formatBand(currency, group.party), group.count]) {
                    historyElement(key === "total" ? "th" : "td", String(value), row);
                }
            }
        }
        if (currencies.some(([code]) => code !== selected.plan.currency)) {
            historyElement("p", "Conversion to " + selected.plan.currency + " unavailable. Amounts stay in their original currency.", summary);
        }
        if (costs.total.priced) historyElement("p", "Source-priced subtotal · " + formatBand(selected.plan.currency, costs.total.per_person) + " per person. Excludes local comparisons.", summary);
        if (count > listed) historyElement("p", "Guide estimates use local meal ranges or named venue listings. They do not establish budget compliance.", summary);
        const missing = selected.plan.activities.filter(a => !a.planning_price).map(a => a.title);
        if (missing.length) historyElement("p", "No price available for " + missing.join(", ") + ".", summary);
        historyElement("p", "Lodging · " + costs.lodging + ". " + costs.transportation + ".", summary);
    } else if (costs && !costs.total.priced) {
        historyElement("h3", "No reliable prices yet", summary);
        historyElement("p", "The available sources don't support a spending range. Check venue links before budgeting.", summary);
    } else if (costs) {
        historyElement("h3", "Estimated costs in " + selected.plan.currency, summary);
        const table = document.createElement("table");
        summary.append(table);
        const heading = table.insertRow();
        for (const title of ["Category", "Per person", "Whole group", "Unpriced"]) historyElement("th", title, heading);
        const range = values => formatBand(selected.plan.currency, values);
        for (const [key, label] of [["activities", "Experiences"], ["food", "Meals"], ["total", "Priced stops"]]) {
            const row = table.insertRow();
            const group = costs[key];
            historyElement("th", label, row);
            for (const value of [range(group.per_person), range(group.party), group.unknown]) {
                historyElement("td", String(value), row);
            }
        }
        historyElement("p", "Lodging · " + costs.lodging + ". " + costs.transportation +
            ". Estimates include published ranges. Unpriced stops are excluded.", summary);
    }
    let budget = "";
    if (!costs && selected.plan.known_activity_total_usd != null) {
        budget = " Activity subtotal with available prices: USD " + selected.plan.known_activity_total_usd + " for the party.";
    }
    if (!costs && selected.plan.known_food_total_usd != null) {
        budget += " Meal subtotal with available prices: USD " + selected.plan.known_food_total_usd + " for the party.";
    }
    if (selected.plan.rate_date) budget += " Conversion estimates use ECB rates dated " + selected.plan.rate_date + ".";
    budget += budgetSummary(selected.plan);
    planNote.textContent = (selected.plan.note ?? "") + coverage + budget;
    planNote.hidden = !planNote.textContent;

    restore.hidden = !lastSaved || selected === lastSaved;
    const stays = document.querySelector("#lodgings");
    stays.replaceChildren();
    const options = selected.plan.lodging_options ?? [];
    if (selected.plan.lodging_booked === false) {
        stays.textContent = selected.version ? "Lodging: " + (selected.plan.lodging?.title ?? "Undecided") :
            options.length ? "Choose a possible stay or leave it undecided." :
            "I couldn’t verify a named stay for these dates. Accommodation is still needed.";
        stays.append(" Prices and availability unverified.");
        for (const [index, option] of options.entries()) {
            if (selected.version && selected.plan.lodging && selected.plan.lodging.source_url !== option.source_url) continue;
            const label = document.createElement("label");
            if (!selected.version) {
                const radio = document.createElement("input");
                radio.type = "radio";
                radio.name = "stay";
                radio.value = index;
                label.append(radio);
            }
            const link = document.createElement("a");
            link.href = option.source_url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = option.title;
            label.append(link);
            stays.append(label);
        }
    }
    const mapArea = document.querySelector("#saved-map");
    mapArea.replaceChildren();
    workspace(selected);

    if (selected.plan.activities) {
        addGeography(mapArea, selected, "/sample/trips/" + encodeURIComponent(selected.trip_id));
    }
    const actions = document.querySelector("#agent-actions");
    actions.replaceChildren();
    actions.hidden = true;
    if (autoMap || (selected.plan.assessment && document.body.dataset.planner==="agent")) {
        const trip = selected;
        save.hidden = Boolean(trip.proposed || (trip.version && !trip.token));
        save.textContent = trip.version ? "Save changes" : "Save trip";
        preview.querySelector("h2").textContent = trip.proposed ? "Proposed changes" :
            trip.token ? "Working itinerary · unsaved" : trip.version ? "Saved itinerary" : "Working itinerary";
        if (trip.token && trip.original) {
            actions.hidden=false;
            const act = (label,handler)=>{
                const button=historyElement("button",label,actions);
                button.type="button";
                button.onclick=()=>{
                    if (saving || selected!==trip || sendMessage.disabled) return;
                    handler();
                    save.disabled=Boolean(selected.version && !selected.token);
                    renderPlan();
                    messageInput.focus();
                };
            };
            if (trip.proposed) act("Apply changes",()=>{
                trip.proposed=false;
                chatLine("Planner","Applied to your working trip. Keep chatting or save to reopen it later.");
                status.textContent="Changes applied · not saved";
            });
            act(trip.proposed?"Discard changes":"Undo last change",()=>{
                selected=editing=trip.original;
                status.textContent=selected.token?"Previous working itinerary restored.":
                    selected.version?"Saved itinerary restored.":"Original preview restored.";
                chatLine("Planner",status.textContent);
            });
        }
        return;
    }
    save.hidden = Boolean(selected.version && !selected.token);
    save.textContent = selected.version ? "Accept and save changes" : "Accept and save plan";
    preview.querySelector("h2").textContent = selected.token ? "Unsaved changes" : selected.version ? "Saved itinerary" : "Trip preview";
}

function budgetSummary(plan) {
    let intro = plan.budget_style ? " Spending style · " + styleNames[plan.budget_style] + "." : "";
    for (const [category, cap] of Object.entries(plan.daily_limits ?? {})) {
        intro += " Daily " + category + " limit · " + plan.currency + " " + Number(cap).toFixed(2) + " per person.";
    }
    if (plan.budget_description) intro += " " + plan.budget_description + ".";
    else if (plan.overall_limit != null) intro += " Overall limit · " + plan.currency + " " + plan.overall_limit + " per person.";
    if (!Object.keys(plan.budget_totals ?? {}).length) return intro;
    return intro + " Your limits in " + plan.currency + ". " +
        Object.entries(plan.budget_totals).map(([category, totals]) =>
            category[0].toUpperCase() + category.slice(1) + " " + plan.currency + " " + totals.per_person +
            " per person, " + plan.currency + " " + totals.party + " for the party."
        ).join(" ");
}

restore.onclick = () => {
    if (!lastSaved || (selected && !canLeave())) return;
    activePreview?.abort();
    tripRevision++;
    selected = lastSaved;
    renderPlan();
    preview.hidden = false;
    save.disabled = true;
    if (selected.plan.activities) startEditing(selected);
    status.textContent = "";
};

const historyList = document.querySelector("#history");
const historyStatus = document.querySelector("#history-status");

function historyElement(tag, text, parent) {
    const element = document.createElement(tag);
    element.textContent = text;
    parent.append(element);
    return element;
}

function historyLink(text, path, parent) {
    const link = historyElement("a", text, parent);
    link.href = path;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
}

async function loadSavedTrips(ticket) {
    await exchange("/sample/session");
    const trips = await exchange("/sample/saved");
    if (ticket !== loadNumber) return;
    historyList.replaceChildren();
    historyStatus.textContent = trips.length ? "" : "No saved trips yet.";
    const past = trip => {
        const parts = new Intl.DateTimeFormat("en", {timeZone: trip.zone, year: "numeric", month: "2-digit", day: "2-digit"}).formatToParts(new Date());
        return trip.end < ["year", "month", "day"].map(k => parts.find(p => p.type === k).value).join("-");
    };
    const recaps = historyElement("details", "", historyList);
    recaps.hidden = !trips.some(past);
    historyElement("summary", "Past trip recaps", recaps);
    const recap = historyElement("form", "", recaps);
    const year = historyElement("input", "", historyElement("label", "Recap year", recap));
    Object.assign(year, {type: "number", value: new Date().getFullYear(), min: 1, max: 9999, required: true});
    const month = historyElement("select", "", historyElement("label", "Recap month", recap));
    month.add(new Option("All months", ""));
    for (let index = 0; index < 12; index++) {
        month.add(new Option(new Intl.DateTimeFormat(undefined, {month: "long"}).format(new Date(2025, index)), index + 1));
    }
    historyElement("button", "Show recap", recap);
    const recapStatus = historyElement("p", "", recap);
    recapStatus.setAttribute("role", "status");
    recap.onsubmit = async event => {
        event.preventDefault();
        try {
            const report = await exchange("/sample/recap?" + new URLSearchParams(
                month.value ? {year: year.value, month: month.value} : {year: year.value},
            ));
            recapStatus.textContent = report.trips ?
                report.trips + " completed trips · " + report.planned + " planned activities · " +
                report.completed + " reported visits · " + report.highlights + " favorite visits" :
                "No completed live trips in this period.";
        } catch (error) {
            recapStatus.textContent = error.message;
        }
    };
    const filters = document.querySelector("#trip-filters");
    filters.replaceChildren();
    const groups = [["All trips", () => true], ["Upcoming", t => !past(t)], ["Past", past]];
    for (const [name, include] of groups) {
        const button = historyElement("button", name+"  "+trips.filter(include).length, filters);
        button.setAttribute("aria-pressed", String(name === "All trips"));
        button.onclick = () => {
            for (const item of filters.children) item.setAttribute("aria-pressed", String(item === button));
            const cards = historyList.querySelectorAll(".trip-card");
            cards.forEach((card,i) => card.hidden = !include(trips[i]));
            recaps.hidden = name === "Upcoming" || !trips.some(past);
            historyStatus.textContent = trips.some(include) ? "" : "No trips in this view yet.";
        };
    }
    for (const trip of trips) {
        const card = historyElement("article", "", historyList);
        card.className = "trip-card";
        const cover = historyElement("button", "", card);
        cover.className = "trip-image";
        cover.setAttribute("aria-label", "Open " + trip.destination);
        if (/^(rome|roma)(,|$)/i.test(trip.destination.trim())) {
            const image = historyElement("img", "", cover);
            image.alt = "";
            image.src = "/static/brand/rome-hero.png";
        } else {
            historyElement("span", trip.destination, cover).className="postcard";
        }
        historyElement("span",past(trip) ? "Past" : "Upcoming",cover).className="trip-state";
        const info=historyElement("div","",card);
        info.className="trip-info";
        historyElement("h2",trip.destination,info);
        const days = 1 + Math.round((Date.parse(trip.end)-Date.parse(trip.start))/86400000);
        const dateText = new Intl.DateTimeFormat(undefined,{dateStyle:"medium",timeZone:"UTC"});
        const span = dateText.formatRange(new Date(trip.start),new Date(trip.end));
        historyElement("p",span+" · "+days+(days===1?" day":" days")+
            (trip.party_size ? " · "+trip.party_size+(trip.party_size===1?" traveler":" travelers") : ""),info);
        const endpoint = "/sample/trips/" + encodeURIComponent(trip.trip_id);
        const edit = historyElement("button", "Open trip", info);
        edit.className = "button soft";
        edit.onclick = cover.onclick = () => {
            if (!available() || !canLeave()) return;
            resetPlanner();
            lastSaved = {...trip, data: new Map(Object.entries(trip))};
            restore.click();
            rememberTrip(trip);
        };
        const extra = historyElement("details","",info);
        historyElement("summary","Downloads and details",extra);
        if (trip.plan.budget_totals) historyElement("p", budgetSummary(trip.plan).trim(), extra);
        const links = historyElement("p", "", extra);
        historyLink("Preview printable itinerary", endpoint + "/export/html?version=" + trip.version, links);
        links.append(" · ");
        historyLink("Download HTML", endpoint + "/export/html?download=true&version=" + trip.version, links);
        links.append(" · ");
        historyLink("Download calendar file", endpoint + "/export/ics?version=" + trip.version, links);
        historyElement("p", "Import the calendar file manually. Repeat imports may create duplicates.", extra);

        if (!past(trip)) continue;
        const reviews = historyElement("details", "", card);
        historyElement("summary", "Review this past trip", reviews);
        const feedbackStatus = historyElement("p", "", reviews);
        feedbackStatus.setAttribute("role", "status");
        const saveReport = async (button, updates) => {
            button.disabled = true;
            try {
                await exchange(endpoint + "/report", {
                    expected_version: trip.version, request_id: crypto.randomUUID(), ...updates,
                });
                feedbackStatus.textContent = "Saved.";
            } catch (error) {
                feedbackStatus.textContent = error.message;
            } finally {
                button.disabled = false;
            }
        };
        for (const [index, item] of (trip.plan.activities ?? [trip.plan]).entries()) {
            const row = historyElement("fieldset", "", reviews);
            historyElement("legend", item.title, row);
            stopIntroduction(row, item.intro);
            if (item.context_note) historyElement("p", item.context_note, row);
            const report = trip.report.reports?.[trip.activity_ids[index]];
            const rating = historyElement("select", "", historyElement("label", "Rating", row));
            rating.add(new Option("Unrated", ""));
            for (let star = 1; star <= 5; star++) rating.add(new Option(String(star), String(star)));
            rating.value = report?.rating ?? "";
            const favorite = historyElement("input", "", historyElement("label", "Favorite", row));
            favorite.type = "checkbox";
            favorite.checked = report?.favorite ?? false;
            const visited = historyElement("input", "", historyElement("label", "Visited", row));
            visited.type = "checkbox";
            visited.checked = report?.visited ?? false;
            const button = historyElement("button", "Save activity feedback", row);
            button.onclick = () => saveReport(button, {
                index, rating: rating.value ? Number(rating.value) : null, favorite: favorite.checked, visited: visited.checked,
            });
        }
        const completion = historyElement("input", "", historyElement("label", "Trip completed", reviews));
        completion.type = "checkbox";
        completion.checked = trip.report.completed ?? false;
        const feedback = historyElement("textarea", "", historyElement("label", "Private post-trip feedback", reviews));
        feedback.maxLength = 2000;
        feedback.value = trip.report.feedback ?? "";
        feedback.disabled = !completion.checked;
        completion.onchange = () => { feedback.disabled = !completion.checked; };
        const button = historyElement("button", "Save trip feedback", reviews);
        button.onclick = () => saveReport(button, {
            completed: completion.checked, feedback: completion.checked && feedback.value.trim() ? feedback.value : null,
        });
    }
}

async function refreshTrips() {
    historyList.replaceChildren();
    document.querySelector("#trip-filters").replaceChildren();
    historyStatus.textContent = "Finding your saved trips…";
    const ticket = loadNumber;

    try {
        await loadSavedTrips(ticket);
    } catch (error) {
        if (ticket !== loadNumber) return;
        historyStatus.textContent = error.message;
        historyElement("button","Try again",historyStatus).onclick = refreshTrips;
    }
};

let leaflet;
function loadLeaflet() {
    if (!leaflet) {
        leaflet = new Promise((resolve, reject) => {
            const css = document.createElement("link");
            css.rel = "stylesheet";
            css.href = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css";
            css.integrity = "sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=";
            css.crossOrigin = "anonymous";
            document.head.append(css);
            const script = document.createElement("script");
            script.src = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js";
            script.integrity = "sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=";
            script.crossOrigin = "anonymous";
            script.onload = resolve;
            script.onerror = () => { leaflet = undefined; css.remove(); script.remove(); reject(); };
            document.head.append(script);
        });
    }
    return leaflet;
}

function milesBetween(a, b) {
    const radians = Math.PI / 180;
    const lat = (b.latitude - a.latitude) * radians / 2;
    const lon = (b.longitude - a.longitude) * radians / 2;
    const value = Math.sin(lat) ** 2 + Math.cos(a.latitude * radians) *
        Math.cos(b.latitude * radians) * Math.sin(lon) ** 2;
    return 2 * 3958.7613 * Math.asin(Math.sqrt(Math.min(1, value)));
}

const lookupPermissions = new Set(), pausedMaps = new Set();
function addGeography(card, trip, endpoint) {
    const active = card.id === "saved-map";
    const counts = new Map();
    const numbers = trip.plan.activities.map((a,index)=>{
        const day=a.starts_at.slice(0,10);
        counts.set(day,(counts.get(day)||0)+1);
        return autoMap ? counts.get(day) : index+1;
    });
    const mapLabel = n => autoMap ? pretty(trip.plan.activities[n-1].starts_at.slice(0,10))+" · "+numbers[n-1] : String(n);
    const current = active ? board : null;
    historyElement("h3", autoMap?"Map and transfers":"Map, transfers and weather", card);
    historyElement("p", autoMap?"Only verified public locations are pinned.": "Look up public venues and addresses on OpenStreetMap, check listed venue websites and send public coordinates to Open-Meteo. Your own location stays private. Loading enables updates as you edit or reopen this trip in this tab.", card);
    const button = historyElement("button", autoMap?"Load map":"Load public venue map and weather", card);
    let page = 0;
    const checks = new Map();
    const output = historyElement("div", "", card);
    output.setAttribute("aria-live", "polite");
    let map;
    const options = autoMap ? historyElement("details","",card) : null;
    if (options) {
        options.hidden=true;
        historyElement("summary","Map options",options);
        historyElement("p","Automatic lookups check public venue websites and share venue names and addresses with OpenStreetMap. Your location stays private.",options);
    }
    const cancel=historyElement("button","Stop lookup",options || card);
    button.dataset.testid="map-load-venues";
    cancel.dataset.testid="map-stop-lookup";
    output.before(options || cancel);
    cancel.hidden=true;
    let controller;
    const version=trip.version, token=trip.token;
    const stale=()=>!output.isConnected || (active && (trip !== selected || current!==board ||
        trip.version!==version || trip.token!==token));
    cancel.onclick=()=>{
        pausedMaps.add(trip.trip_id);
        lookupPermissions.delete(trip.trip_id);
        controller?.abort();
    };
    if (current) current.dispose=()=>{controller?.abort();map?.remove();};
    button.onclick = async () => {
        button.disabled = true;
        if(current) {
            current.draw=null;
            for (const chip of current.weather.values()) chip.textContent="Checking weather…";
        }
        map?.remove();
        controller=new AbortController();
        cancel.hidden=false;
        if (options) options.hidden=false;
        page=0;
        checks.clear();
        map = undefined;
        output.replaceChildren();
        try {
            pausedMaps.delete(trip.trip_id);
            lookupPermissions.add(trip.trip_id);
            let result, redraw;
            const progress = historyElement("p","Locating public stops…",output);
            const renderMap = async () => {
                if (!result.center && !result.places.length) return;
                if (map) {
                    if (redraw && (!current || current.view==="Map")) redraw();
                    return;
                }
            try {
                await loadLeaflet();
                if(stale() || controller.signal.aborted) return;
                const surface = historyElement("div", "", output);
                output.prepend(surface);
                surface.className = "venue-map";
                map = L.map(surface);
                const center=result.center || result.places[0];
                map.setView([center.latitude,center.longitude],12);
                const observer=new ResizeObserver(()=>{
                    if (surface.isConnected && surface.clientWidth && map) map.invalidateSize({pan:false});
                    else if (!surface.isConnected) observer.disconnect();
                });
                observer.observe(surface);
                if(current) current.dispose=()=>{controller?.abort();observer.disconnect();map?.remove();};
                L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
                    maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
                }).addTo(map);
                const filter = historyElement("select","", historyElement("label","Map day",output));
                const days = [...new Set(trip.plan.activities.map(a=>a.starts_at.slice(0,10)))];
                filter.add(new Option("All days",""));
                for (const day of days) filter.add(new Option(day,day));
                if(active) filter.parentElement.hidden=true;
                const legend=el("div","",output);
                legend.className="tags";
                surface.after(legend);
                for(const kind of new Set(trip.plan.activities.map(kindOf))) {
                    const tag=el("span",kind,legend);
                    tag.dataset.kind=kind;
                    tag.prepend(symbol(kind));
                }
                const markers = L.layerGroup().addTo(map);
                const draw = () => {
                    let chosen;
                    map.invalidateSize();
                    markers.clearLayers();
                    const points = [];
                    const visible = result.places.filter(p => !filter.value || p.day === filter.value);
                    for (const place of visible) {
                        if (result.duplicates?.[place.number] && visible.some(p=>p.number===result.duplicates[place.number])) continue;
                        const point = [place.latitude,place.longitude];
                        const a=trip.plan.activities[place.number-1];
                        const kind=kindOf(a);
                        const label=document.createElement("div");
                        el("strong",place.name,label);
                        if(place.meeting_address) el("p","Meeting point · "+place.meeting_address,label);
                        el("p",pretty(place.day)+" · "+a.starts_at.slice(11,16)+" · "+kind+" · "+stopPrice(a,trip.plan),label);
                        el("small","Approximate location · ",label);
                        historyLink("Directions","https://www.openstreetmap.org/directions?to="+encodeURIComponent(point.join(",")),label);
                        if(current) action(label,"View activity",()=>{
                            current.show("Itinerary",place.day);
                            const card=current.cards[place.number-1];
                            card.closest("ol").parentElement.hidden=false;
                            card.closest(".day-block").querySelector(".day-heading").setAttribute("aria-expanded","true");
                            card.focus();
                        });
                        const pin=document.createElement("span");
                        pin.dataset.kind=kind;
                        pin.append(symbol(kind));
                        el("b",String(numbers[place.number-1]),pin);
                        const icon=L.divIcon({className:"ws-pin",iconSize:[36,36],html:pin});
                        const marker=L.marker(point,{icon,title:place.name,alt:place.name}).addTo(markers).bindPopup(label);
                        if(current?.selected===place.number) chosen=marker;
                        points.push(point);
                    }
                    if (points.length) map.fitBounds(points,{padding:[20,20],maxZoom:15});
                    else map.setView([center.latitude,center.longitude],12);
                    if(chosen) chosen.openPopup();
                    empty.textContent=current?.selected && !chosen?"Selected stop has no map match yet.":"No map matches for this day.";
                    empty.hidden=Boolean(points.length) && !(current?.selected && !chosen);
                    if(current) current.selected=null;
                };
                const empty = historyElement("p","No confirmed matches for this day.",output);
                filter.onchange = draw;
                if(current) current.draw=day=>{filter.value=day;draw();};
                redraw = draw;
                if(!active) draw();
                else if(current.view==="Map") current.draw(current.day);
            } catch {
                historyElement("p", "Interactive map unavailable. The venue links above are still available.", output);
            }
            };
            if (autoMap) {
                const city = await exchange(endpoint+"/geography", {
                    token, expected_version:version, request_id:crypto.randomUUID(), center_only:true
                },controller.signal);
                if (stale()) return;
                if (city.interrupted) throw new Error("Map service unavailable. Try again later.");
                if (city.center) { result=city; await renderMap(); }
            }
            const queue=[0];
            while(queue.length) {
                page=queue.shift();
                if (stale() || controller.signal.aborted) return;
                try {
                    result = await exchange(endpoint + "/geography", {
                        token, page, expected_version:version, request_id:crypto.randomUUID(),
                    },controller.signal);
                } catch (error) {
                    if (!result?.diagnostics || controller.signal.aborted || stale()) throw error;
                    result.interrupted=true;
                    break;
                }
                if (stale()) return;
                controller.signal.throwIfAborted();
                for (const entry of result.diagnostics || []) {
                    if (entry.status !== "pending" || !checks.has(entry.number)) checks.set(entry.number,entry.status);
                }
                const pins=new Set(result.places.map(p=>p.number));
                const pending=[...checks.values()].filter(x=>x==="pending").length;
                progress.textContent="Located "+result.resolved+" of "+result.eligible+" · "+pending+" pending";
                current?.cards.forEach((card,index)=>{
                    const n=index+1, badge=card.querySelector(".location-status");
                    if(!badge) return;
                    const status=checks.get(result.duplicates?.[n] ?? n);
                    const precision=result.places.find(p=>p.number===n)?.precision;
                    badge.textContent=precision==="address"?"Address only":precision==="meeting"?"Meeting point":
                        pins.has(n)?"On map":status==="pending"?"Pending":"Unresolved";
                    badge.setAttribute("aria-label",badge.textContent+" · "+trip.plan.activities[index].title);
                });
                await renderMap();
                if(result.interrupted) break;
                if(page+1<result.pages) queue.push(page+1);
                else if(page+1===result.pages) {
                    for(const retry of result.retry_pages || []) queue.push(result.pages+retry);
                }
            }
            cancel.hidden=true;
            progress.remove();
            if(current) {
                for(const [day,chip] of current.weather) {
                    chip.textContent=result.outside_forecast?"Outside forecast window":"Weather unavailable";
                    chip.title="View map and weather";
                }
            }
            button.textContent = result.interrupted ? "Resume lookup" : autoMap?"Refresh locations":"Refresh locations & forecast";
            const pending=[...checks.values()].filter(x=>x==="pending").length;
            historyElement("p", (result.interrupted?"Lookup interrupted. ":"")+"Located "+result.resolved+" of "+
                result.eligible+" distinct public locations · "+(result.eligible-result.resolved-pending)+
                " unresolved · "+pending+" pending",output);
            const fallback = historyElement("details","",output);
            historyElement("summary", "Venue links · unlocated or unchecked stops", fallback);
            if(autoMap && result.unknown.length && !result.interrupted)
                historyElement("p","Research location uses a web search and may use one GPT request from the project allowance.",fallback);
            for (const name of result.unknown) {
                const number=parseInt(name,10);
                const line=historyElement("p",(numbers[number-1]?name.replace(/^\d+/,mapLabel(number)):name)+" · "+(checks.get(number)||"No public source"),fallback);
                const a=trip.plan.activities[number-1];
                if(autoMap && a && !result.interrupted && !a.pickup_only && !a.meeting_address && checks.has(number)) {
                    const retry=historyElement("button","Research location",line);
                    retry.type="button";
                    retry.onclick=async()=>{
                        if(stale() || button.disabled) return;
                        retry.disabled=button.disabled=true;
                        try {
                            const response=await exchange(endpoint+"/geography",{
                                token,expected_version:version,research_stop:number,request_id:crypto.randomUUID()
                            },controller.signal);
                            if(stale()) return;
                            if (response.located) {
                                button.disabled=false;
                                button.click();
                            } else retry.textContent="No confirmed address found";
                        } catch(error) { retry.textContent=error.message; }
                        finally { if (!stale() && retry.isConnected) button.disabled=false; }
                    };
                }
                if(a?.venue_url) historyLink(" · Venue page",a.venue_url,line);
            }
            for (const place of result.places) {
                if (active && (place.listing || place.checked_website)) {
                    const stop = document.getElementById("stop-"+place.number);
                    stop.querySelector(".map-listing")?.remove();
                    const holder = historyElement("div","",stop.querySelector("details")||stop);
                    holder.className="map-listing";
                    if (place.checked_website) {
                        historyLink("Venue website",place.checked_website,holder);
                        stop.querySelector(".page-status")?.remove();
                    }
                    if (place.address_source) historyLink("Address source",place.address_source,holder);
                    if (place.listing) historyLink(place.precision==="address"?"View street address on OpenStreetMap":place.checked_website ? " · View place on OpenStreetMap" : "View place on OpenStreetMap",place.listing,holder);
                    historyLink(" · Get directions","https://www.openstreetmap.org/directions?to="+
                        encodeURIComponent(place.latitude+","+place.longitude),holder);
                }
                historyLink(mapLabel(place.number) + ". " + place.name + (place.meeting_address ? " · Meeting point at "+place.meeting_address : place.precision==="address"?" · Street address only, venue unverified":" · approximate location on OpenStreetMap"),
                    "https://www.openstreetmap.org/?mlat=" + place.latitude +
                    "&mlon=" + place.longitude + "#map=15/" + place.latitude + "/" + place.longitude,
                    historyElement("p", "", fallback));
            }
            const transfers = historyElement("details","",output);
            historyElement("summary", "Transfers · " + result.legs.filter(leg=>leg.walk!=null).length + " walking estimates", transfers);
            historyElement("p","Walking estimates use straight-line distance and a pace allowance. Routed times are shown separately when available. Allow at least 10 extra minutes to transfer.",transfers);
            for (const leg of result.legs) {
                const routed = Object.entries(leg.routes || {}).map(([mode, minutes]) =>
                    mode + " " + minutes + " min" + (minutes + 10 > leg.gap ? " (tight connection)" : ""));
                if (!routed.length && leg.walk == null) continue;
                const text = "To the next stop · " +
                    (routed.length ? "Routed · " + routed.join(", ") : leg.walk == null ? "Travel time unknown" : "Approx. " + leg.walk + " min walking" +
                    (leg.walk + 10 > leg.gap ? " · Tight connection, check directions" : ""));
                historyElement("p",text,transfers);
                if (active) {
                    const row = document.getElementById("stop-"+leg.start);
                    row.querySelector(".transfer")?.remove();
                    historyElement("p",text+(leg.gap>=90?" · "+Math.floor(leg.gap/60)+"h "+leg.gap%60+"m available, including travel":""),
                        row).className="transfer";
                }
            }
            if (!autoMap) {
            const temperatures = historyElement("div", "", output);
            if (!result.weather.length) historyElement("p", result.outside_forecast
                ? "Your dates are outside the forecast window. Weather covers today and the next 15 days."
                : "Forecast unavailable for these dates.", temperatures);
            else {
                const units = historyElement("select", "", historyElement("label", "Temperature units", output));
                units.add(new Option("Celsius", "c"));
                units.add(new Option("Fahrenheit", "f"));
                const display = () => {
                    temperatures.replaceChildren();
                    for (const day of result.weather) {
                        const high = units.value === "f" ? day.high * 1.8 + 32 : day.high;
                        const low = units.value === "f" ? day.low*1.8+32 : day.low;
                        const chip=current?.weather.get(day.day);
                        if(chip) {
                            chip.textContent=(day.rain>=45?"☂ ":"☁ ")+(day.condition||"Forecast")+" · "+
                                (day.low==null?"":Math.round(low)+"–")+Math.round(high)+(units.value==="f"?" °F":" °C")+
                                (day.rain==null?"":" · "+day.rain+"% rain")+" · Open-Meteo";
                            chip.title=day.advice||"View forecast details";
                        }
                        historyElement("p", day.day + " · " + (day.condition || "") +
                            (day.rain == null ? "" : " · Precipitation " + day.rain + "%") +
                            (day.low == null ? "" : " · low " + low.toFixed(1)) + " · high " + high.toFixed(1) +
                            (units.value === "f" ? " °F" : " °C") + " · Open-Meteo · retrieved " +
                            new Date(day.fetched).toLocaleString(), temperatures);
                        if (day.advice) historyElement("p", day.advice, temperatures);
                        if (day.current != null) {
                            const current = units.value === "f" ? day.current * 1.8 + 32 : day.current;
                            historyElement("p", "Current " + current.toFixed(1) +
                                (units.value === "f" ? " °F" : " °C") + " · Open-Meteo · observed " +
                                new Date(day.observed).toLocaleString(), temperatures);
                        }
                    }
                };
                units.onchange = display;
                display();
            }
            }
            if (!result.places.length && !result.center) {
                historyElement("p","No verified map center yet. Check the lookup details or try another group of stops.",output);
                return;
            }
            const radius = historyElement("input", "", historyElement("label", "Nearby radius (miles)", output));
            Object.assign(radius, {type: "number", min: 1, max: 25, step: 1, value: 10, required: true});
            const nearbyButton = historyElement("button", "Filter by my current location", output);
            const nearbyResult = historyElement("p", "", output);
            nearbyButton.onclick = () => {
                if (!radius.reportValidity()) return;
                if (!navigator.geolocation) {
                    nearbyResult.textContent = "Location unavailable.";
                    return;
                }
                navigator.geolocation.getCurrentPosition(({coords}) => {
                    const names = result.places.map(place => [place, milesBetween(coords, place)])
                        .filter(([, distance]) => distance <= Number(radius.value))
                        .sort((a, b) => a[1] - b[1])
                        .map(([place, distance]) => place.name + " (" + distance.toFixed(1) + " mi)");
                    nearbyResult.textContent = names.join(" · ") || "No located venues within this radius.";
                }, () => { nearbyResult.textContent = "Location unavailable."; }, {timeout: 8000});
            };
        } catch (error) {
            if (stale()) return;
            if (current) for(const chip of current.weather.values()) chip.textContent="Weather unavailable · Retry in Map";
            historyElement("p", controller.signal.aborted ? "Lookup stopped. Remaining venues were not checked." : error.message,output);
            button.textContent="Resume lookup";
        } finally {
            cancel.hidden=true;
            if (options) options.hidden=true;
            button.disabled = false;
        }
    };
    if (active && (autoMap ? !pausedMaps.has(trip.trip_id) : lookupPermissions.has(trip.trip_id))) button.click();
    if (!active) card.addEventListener("toggle", () => {
        if (card.open && lookupPermissions.has(trip.trip_id) && !button.disabled) button.click();
    });
}

// One workspace per live preview. Retain the chosen view and date across edits.
const el = historyElement;
let board;
function kindOf(a) {
    const type = a.characteristics?.subtype || "";
    if (a.category === "food") return a.venue_type==="Café" && !["Lunch","Dinner"].includes(a.slot) ? "Café" : "Food";
    if (a.lesson || /tour|class|workshop/.test(type)) return "Experience";
    if (/market|shopping/.test(type)) return "Market";
    if (a.characteristics?.outdoor || /park|walk|viewpoint|square/.test(type)) return "Explore";
    return "Culture";
}
const glyphs = {
    Food:"M4 3v6q0 4 4 4t4-4V3M8 3v18M19 21V3q-4 4-4 10h4",
    Café:"M3 8h14v5a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6ZM17 9h2a3 3 0 0 1 0 6h-2M7 3v2m5-2v2M3 22h16",
    Culture:"M2 9h20L12 3 2 9ZM5 12v6m5-6v6m4-6v6m5-6v6M3 21h18",
    Explore:"M12 2 5 11h3l-5 7h18l-5-7h3L12 2ZM12 18v4",
    Experience:"M10 3l2 7 7 2-7 2-2 7-2-7-7-2 7-2 2-7ZM19 2v5m-2-2h5",
    Market:"M4 8h16l1 13H3ZM8 10V6a4 4 0 1 1 8 0v4",
    Map:"M2 5l7-3 6 3 7-3v17l-7 3-6-3-7 3ZM9 2v17M15 5v17",
    Budget:"M3 6h18v14H3V6l15-3v3M21 11h-6v5h6",
    Itinerary:"M3 5h18v16H3ZM7 2v6m10-6v6M3 11h18M8 15h2m4 0h2"
};
function symbol(kind) {
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.setAttribute("viewBox","0 0 24 24");
    svg.setAttribute("class","ws-icon");
    svg.setAttribute("aria-hidden","true");
    const path=document.createElementNS(svg.namespaceURI,"path");
    path.setAttribute("d",glyphs[kind]);
    svg.append(path);
    return svg;
}
function action(parent,label,fn) {
    const b=el("button",label,parent);
    b.type="button";
    b.onclick=fn;
    return b;
}
const band=(unit,values)=> values?.length ? unit+" "+[...new Set(values)].join("–") : "Price unknown";
function offerLabel(q) {
    const original=band(q.currency,[q.low,q.high]);
    const exchange=q.converted ? " ≈ "+band(q.target,q.converted)+" · ECB "+q.rate_date : q.target && q.target!==q.currency ? " · Conversion unavailable" : "";
    const basis=q.unit==="room/night"?"per room per night":"per "+q.unit;
    return (q.kind==="from"?"From ":q.kind==="approximate"?"About ":"")+original+" "+basis+exchange;
}
function stopPrice(a,plan) {
    if (a.price_conflict) return "Conflicting prices · check source";
    if (a.eligibility_needed || (!a.planning_price && a.offers?.length)) return "Price unknown · check conditions";
    const p=a.planning_price;
    if (p?.kind==="listed" && p.per_person?.length && p.per_person.every(n=>Number(n)===0)) {
        return a.category!=="food" && (/^free\b/i.test(a.price_quote||"") || a.offers?.some(q=>q.kind==="free"))
            ? "Free admission" : "Listed zero · check conditions";
    }
    return p ? band(p.currency,p.per_person)+" · "+p.kind :
        a.per_person_estimate!=null ? plan.currency+" "+a.per_person_estimate+" est." : "Price unknown";
}
function pretty(day,options={month:"short",day:"numeric"}) {
    return new Date(day+"T12:00:00").toLocaleDateString("en-US",options);
}
function dayCosts(rows,unit,multiplier=1) {
    const prices=rows.map(a=>a.planning_price).filter(p=>p?.currency===unit && p.per_person?.length);
    if (!prices.length) return null;
    const values=[0,1].map(i=>prices.reduce((s,p)=>s+Math.round(100*(multiplier>1 && p.party ? Number(p.party[i]??p.party[0]) :
        Number(p.per_person[i]??p.per_person[0])*multiplier)),0)/100);
    return {values,text:band(unit,values.map(n=>n.toFixed(2))),count:prices.length};
}
function workspace(trip) {
    const plan=trip.plan, data=trip.data, rows=plan.activities;
    const old=board?.id===trip.trip_id ? board : null;
    board?.dispose?.();
    board=null;
    const tabs=document.querySelector("#ws-tabs"), hero=document.querySelector("#ws-hero"),
        filters=document.querySelector("#ws-days"), timeline=document.querySelector("#activities"),
        mapPanel=document.querySelector("#saved-map"), cost=document.querySelector("#cost-summary"),
        stages=document.querySelector("#ws-itinerary"), budget=document.querySelector("#ws-budget");
    for (const area of [tabs,hero,filters,budget]) area.replaceChildren();
    stages.hidden=false;
    filters.hidden=tabs.hidden=hero.hidden=!rows;
    budget.hidden=mapPanel.hidden=true;
    if (!rows) return;
    showChat(true);
    manual.hidden=savedSection.hidden=true;
    const city=data.get("destination") || trip.destination;
    const start=data.get("start") || rows[0].starts_at.slice(0,10), end=data.get("end")||start;
    const dates=[];
    for(let t=Date.parse(start); t<=Date.parse(end) && dates.length<10;t+=86400000) dates.push(new Date(t).toISOString().slice(0,10));
    const b=board={id:trip.trip_id,view:old?.view||"Itinerary",day:old?.day||"",dates,rows,
        group:old?.group||false,weather:new Map(),cards:[...timeline.children]};
    if (!dates.includes(b.day)) b.day="";
    const panel=document.querySelector("#ws-scroll");
    hero.className=/^rome(?:,|$)/i.test(city)?"rome":"";
    el("small","YOUR TRIP",hero);
    el("h1",city,hero);
    const people=data.get("party_size") || trip.party_size;
    el("span",pretty(start)+" – "+pretty(end,{month:"short",day:"numeric",year:"numeric"})+
        " · "+dates.length+(dates.length===1?" day":" days")+(people?" · "+people+(+people===1?" traveler":" travelers"):""),hero);
    if (plan.assessment) {
        const info = el("p",[plan.assessment.status,...plan.assessment.issues,...(plan.rest_days||[]).map(d=>d+" · planned rest")].join(" · "),hero);
        if(plan.run?.warning) info.textContent+=" · Review interrupted: "+plan.run.warning;
        if(plan.run) info.textContent+=" · "+plan.run.searches_left+" searches left at preview";
        info.className="agent-status";
        info.setAttribute("role","status");
    }
    const nodes={Itinerary:stages,Map:mapPanel,Budget:budget};
    b.show=(name,day=b.day)=>{
        b.view=name;
        b.day=day;
        for (const [v,node] of Object.entries(nodes)) node.hidden=v!==name;
        for(const btn of tabs.children) btn.setAttribute("aria-pressed",String(btn.dataset.view===name));
        for(const btn of filters.children) btn.setAttribute("aria-pressed",String(btn.dataset.date===day));
        for(const node of timeline.children) node.hidden=!!day && node.dataset.day!==day;
        filters.hidden=name==="Budget";
        hero.hidden=name!=="Itinerary";
        panel.scrollTop=0;
        if(name==="Map") requestAnimationFrame(()=>b.draw?.(day));
    };
    for(const name of Object.keys(nodes)) {
        const btn=action(tabs,name,()=>b.show(name));
        btn.dataset.view=name;
        btn.prepend(symbol(name));
    }
    ["",...dates].forEach((day,i)=>{
        const btn=action(filters,i?"Day "+i:"All days",()=>b.show(b.view,day));
        btn.dataset.date=day;
        if(i) el("small",pretty(day),btn);
    });
    timeline.replaceChildren();
    dates.forEach((day,i)=>{
        const group=el("li","",timeline);
        group.className="day-block";
        group.dataset.day=day;
        const stops=rows.filter(a=>a.starts_at.startsWith(day));
        const inside=el("div","",group);
        const heading=action(group,"",()=>{
            inside.hidden=!inside.hidden;
            heading.setAttribute("aria-expanded",String(!inside.hidden));
        });
        heading.className="day-heading";
        heading.setAttribute("aria-expanded","true");
        group.prepend(heading);
        el("b",String(i+1),heading);
        const meta=el("span","",heading);
        el("small",pretty(day,{weekday:"long",month:"long",day:"numeric"}),meta);
        const themes=[...new Set(stops.filter(a=>a.category!=="food").map(a=>{
            const type=a.characteristics?.subtype;
            return type && type!=="visit" ? type[0].toUpperCase()+type.slice(1) : a.title;
        }))].slice(0,2);
        el("strong",themes.join(" & ") || (stops.length?"Dining":"Free time"),meta);
        if (!autoMap) {
        const weather=action(group,"Check map & weather",()=>b.show("Map",day));
        weather.className="ws-weather";
        b.weather.set(day,weather);
        heading.after(weather);
        }
        if(!stops.some(a=>a.category!=="food")) el("p","Sightseeing is open. No suitable visit was scheduled.",inside).className="open-period";
        const visitMinutes=stops.reduce((n,a)=>n+(Number(a.duration_minutes)||0),0);
        if(stops.length) el("small",stops.length+" stops · "+Math.floor(visitMinutes/60)+"h "+visitMinutes%60+
            "m scheduled, excluding travel and breaks",inside).className="day-duration";
        const list=el("ol","",inside);
        rows.forEach((a,j)=>{
            if(!a.starts_at.startsWith(day)) return;
            const card=b.cards[j],kind=kindOf(a);
            list.append(card);
            card.querySelector("h3")?.remove();
            const title=card.querySelector(".stop-title"), intro=card.querySelector(".stop-intro");
            const time=title.textContent.split(" · ")[0];
            const more=document.createElement("details");
            more.append(...card.childNodes);
            card.append(more);
            const details=el("summary","Details & sources",more);
            more.prepend(details);
            const head=el("div","",card);
            card.prepend(head);
            card.dataset.kind=kind;
            head.className="ws-stop";
            const visual=el("div","",head);
            visual.className="ws-visual";
            visual.append(symbol(kind));
            const image=intro?.querySelector("img");
            if (image && !a.intro.example) visual.append(image);
            else image?.remove();
            const copy=el("div","",head);
            el("small",time+(a.duration_minutes?" · "+a.duration_minutes+" min":""),copy);
            const localNumber=autoMap ? stops.indexOf(a)+1 : j+1;
            title.textContent=localNumber+". "+a.title;
            title.setAttribute("aria-label","Discuss day "+(i+1)+" stop "+localNumber+" "+a.title+" in chat");
            copy.append(title);
            const desc=intro?.querySelector("p");
            if(desc) copy.append(desc);
            if (a.fit) {
                if (a.fit.higher_registered) el("small","Another registered option scored higher. This stop was selected for the proposed schedule.",copy);
                const unknown=Object.keys(a.fit.factors).filter(k=>a.fit.factors[k]===null);
                el("small","Advisory fit "+a.fit.score+"/100"+(unknown.length?" · Unknown: "+unknown.join(", "):""),more);
            }
            if(a.intro?.example) intro?.querySelector("details")?.remove();
            const tags=el("div","",copy);
            tags.className="tags";
            const label=a.category==="food" ? [a.slot,a.venue_type].filter(Boolean).join(" · ") :
                a.venue_type || (a.characteristics?.subtype!=="visit" && a.characteristics?.subtype);
            el("span",label||kind,tags);
            const next=stops[stops.indexOf(a)+1];
            if (next) {
                const gap=Math.round((Date.parse(next.starts_at)-Date.parse(a.ends_at))/60000);
                if(gap>=90) el("small",Math.floor(gap/60)+"h "+gap%60+"m until the next stop · includes travel and free time",copy).className="gap-note";
            }
            el("span",stopPrice(a,plan),tags);
            if(a.hours_verified===false && !a.hours_checked) el("span","Check hours",tags);
            const locate=action(tags,"Check map",()=>{b.selected=j+1;b.show("Map",day);});
            locate.classList.add("location-status");
            locate.dataset.testid="stop-map-status";
            locate.setAttribute("aria-label","Check map for "+a.title);
        });
        const gaps=(plan.meal_gaps || []).filter(g=>g.day===day);
        if(gaps.length) el("p","Open for "+gaps.map(g=>g.period).join(" and ")+". No restaurant was confirmed for this time.",inside).className="open-period";
    });
    if(plan.research_notice) el("p",plan.research_notice,hero);
    if(plan.unmatched_food?.length || plan.unmatched_requests?.length) {
        el("p","Still unconfirmed · "+[...(plan.unmatched_requests||[]),...(plan.unmatched_food||[])].join(", "),hero);
    }
    drawBudget(b,budget,cost,plan,people);
    b.show(b.view);
    requestAnimationFrame(()=>conversation.scrollTop=conversation.scrollHeight);
}
function drawBudget(b,root,source,plan,people) {
    // Keep original totals and currency groups. Only daily charts use rounded display values.
    function paint() {
        root.replaceChildren();
        const top=el("div","",root);
        top.className="budget-head";
        el("small","ESTIMATED BUDGET",top);
        el("h1","Trip spending",top);
        for(const group of [false,true]) {
            const btn=action(top,group?"Whole group":"Per person",()=>{b.group=group;paint();});
            btn.setAttribute("aria-pressed",String(b.group===group));
        }
        const key=b.group?"party":"per_person";
        const groups=Object.entries(plan.planning_ranges||{});
        const count=groups.reduce((s,[,v])=>s+v.total.count,0);
        const assumed=b.rows.filter(a=>a.planning_price?.kind?.includes("traveler"));
        for(const a of assumed) el("p",a.title+" · Estimated using "+a.planning_price.kind+".",top);
        const qualified=assumed.length>0 || b.rows.some(a=>a.offers?.some(q=>q.kind==="from" || q.season || ["child","student","infant","family"].includes(q.unit)));
        if(qualified) el("p","Starting rates and ticket options vary. Check ages, dates and eligibility before booking.",top);
        const needsLodging = plan.lodging_booked===false || Boolean(plan.lodging);
        if(needsLodging) el("p","Lodging is excluded from these stop totals. Room rates are shown separately when available.",top);
        if(plan.meal_gaps?.length) el("p","Open meals are excluded from the total.",top);
        const excluded=b.rows.filter(a=>!a.planning_price);
        if(excluded.length) {
            const missing=el("details","",top);
            el("summary",excluded.length+" stops excluded from this estimate",missing);
            for(const a of excluded) el("p",a.title+" · "+(a.price_conflict?"Conflicting rates":a.offers?.length?"Check ticket type or eligibility":"No supported price"),missing);
        }
        if(count<b.rows.length || qualified || groups.length>1 || needsLodging || plan.meal_gaps?.length) el("p","Partial estimate · We can’t confirm the full trip fits your budget.",top);
        if(groups.length) el("p",count+" of "+b.rows.length+" stops priced · Excludes unknown expenses",top);
        for(const [unit,g] of groups) {
            const grid=el("div","",root);
            grid.className="budget-grid";
            const total=el("div","",grid);
            el("small",count<b.rows.length?"PARTIAL ESTIMATE":"PRICED STOPS",total);
            el("strong",band(unit,g.total[key]),total);
            if (unit===plan.currency && plan.overall_limit!=null) {
                const over=Number(g.total.per_person[0])>Number(plan.overall_limit);
                el("p",over?"Even the low estimate exceeds your limit.":"Compared with "+unit+" "+plan.overall_limit+" per person · Priced stops only",total);
            }
            const dial=el("div","",total);
            dial.className="donut";
            const maximum=Number(g.total[key].at(-1));
            const portion=maximum?100*Number(g.food[key].at(-1))/maximum:0;
            dial.style.setProperty("--ratio",portion+"%");
            el("span",g.total.count+(g.total.count===1?" stop":" stops"),dial);
            dial.hidden=!maximum;
            const breakdown=el("div","",grid);
            el("h3","By category",breakdown);
            for(const [category,label] of [["food","Food & dining"],["activities","Experiences"]]) {
                const line=el("p",label,breakdown);
                line.className="category-row "+category;
                el("b",g[category].count?band(unit,g[category][key]):"No pricing",line);
            }
            el("p",g.total.listed+" with listed prices or ranges · "+(g.total.count-g.total.listed)+" from estimates",breakdown);
            if(maximum) el("small","Chart uses the upper end of each range.",breakdown);
            if (!b.group || Number(people)>0) {
                const daily=el("div","",root);
                daily.className="daily-spend";
                el("h3","Daily estimates · "+unit,daily);
                const amounts=b.dates.map(d=>dayCosts(b.rows.filter(a=>a.starts_at.startsWith(d)),unit,b.group?Number(people):1));
                const max=Math.max(1,...amounts.map(n=>n?.values[1]||0));
                amounts.forEach((value,i)=>{
                    const line=el("div","",daily);
                    el("small",pretty(b.dates[i]),line);
                    const track=el("div","",line);
                    el("i","",track).style.width=(value?.values[1]||0)*100/max+"%";
                    el("span",value?value.text+" · "+value.count+" priced":"No prices",line);
                });
                el("small","Rounded stop estimates only. Unpriced stops and other currencies are excluded.",daily);
            }
        }
        const limits=budgetSummary(plan);
        if(limits) el("p",limits,root);
        if(!count) {
            const empty=el("div","",root);
            empty.className="budget-empty";
            el("h3",b.rows.some(a=>a.offers?.length)?"Ticket options available":"No confirmed prices yet",empty);
            el("p","These sources don’t establish admission or full meal costs. Unknown expenses are excluded, never counted as free.",empty);
            for (const btn of top.querySelectorAll("button")) btn.hidden=true;
            const pending=el("div","",root);
            pending.className="daily-spend";
            el("h3","Expenses to check",pending);
            for (const day of b.dates) {
                const stops=b.rows.filter(a=>a.starts_at.startsWith(day));
                if(stops.length) el("p",pretty(day)+" · "+stops.map(a=>a.title).join(", "),pending);
            }
        }
        if (count && count<b.rows.length) {
            const missing=el("details","",root);
            el("summary",(b.rows.length-count)+" expenses still unknown",missing);
            for(const a of b.rows.filter(a=>!a.planning_price)) el("p",a.title+" · "+(a.slot||"Admission"),missing);
        }
        const evidence=[...b.rows,...(plan.lodging?[plan.lodging]:(plan.lodging_options||[]))].filter(a=>a.offers?.length);
        if (evidence.length) {
            const box=el("div","",root);
            box.className="daily-spend";
            el("h3","Published prices & ticket options",box);
            for (const item of evidence) {
                el("strong",item.title,box);
                if(item.price_conflict) el("p","Sources disagree. Excluded from totals.",box);
                for (const q of item.offers) {
                    const line=el("p",offerLabel(q),box);
                    historyLink(" · Source",q.source,line);
                    if(q.season || !["group","person"].includes(q.unit)) el("small"," · "+q.evidence,line);
                }
            }
            el("p","Discounts and family rates are shown separately. Estimates use the indicated ticket assumptions and exclude unconfirmed room counts.",box);
        }
        if(plan.cost_summary) el("p","Lodging · "+plan.cost_summary.lodging+". "+plan.cost_summary.transportation+".",root);
        const detail=el("details","",root);
        el("summary","Price evidence & exclusions",detail);
        detail.append(source);
        for (const a of b.rows) {
            const row=el("p",a.title+" · "+stopPrice(a,plan)+(a.planning_price?" per person":""),detail);
            if (a.planning_price?.source) historyLink(" · "+a.planning_price.kind,a.planning_price.source,row);
        }
    }
    paint();
}

// Keep only the opaque selection in this tab. The server always authorizes the snapshot.
function rememberTrip(trip) {
    try {
        if (trip) sessionStorage.setItem("trotters:last",trip.trip_id);
        else sessionStorage.removeItem("trotters:last");
    } catch { /* Storage may be disabled. My trips still loads from the server. */ }
}
async function resumeSelection() {
    let id;
    try { id=sessionStorage.getItem("trotters:last"); } catch { return; }
    if (!id) return;
    const ticket=loadNumber;
    try {
        const trip=(await exchange("/sample/saved")).find(t=>t.trip_id===id);
        if (ticket!==loadNumber || selected || dirty() || sendMessage.disabled) return;
        if (!trip) {rememberTrip(null); return;}
        lastSaved={...trip,data:new Map(Object.entries(trip))};
        restore.click();
    } catch {status.textContent="Couldn’t reopen the trip. Try My trips.";}
}

const byId=id=>document.getElementById(id);
let accountMode, accountData, delivery;
const profileStatus=byId("profile-status");
const field=name=>accountForm.elements.namedItem(name);
const readInterests=()=>[...new Set(field("interests").value.split(",").map(x=>x.trim()).filter(Boolean))];
function syncTags(){
    const picked=readInterests();
    for (const tag of byId("interest-tags").children)
        tag.setAttribute("aria-pressed",String(picked.includes(tag.textContent)));
}
for (const interest of ["Art & culture","Local food","Nature","Slow mornings","Nightlife","Shopping","Architecture","Beaches"]) {
    const tag=historyElement("button",interest,byId("interest-tags"));
    tag.type="button";
    tag.onclick=()=>{
        const items=readInterests();
        if (items.includes(interest)) items.splice(items.indexOf(interest),1);
        else if (items.length < 5) items.push(interest);
        else {profileStatus.textContent="Choose up to five interests.";return;}
        field("interests").value=items.join(", ");
        profileChanged=true;
        syncTags();
    };
}
accountForm.oninput=()=>{profileChanged=true;syncTags();};
function setMode(mode) {
    accountMode=mode;
    const editingProfile=mode==="profile", joining=mode==="register";
    accountForm.reset();
    profileChanged=false;
    accountForm.hidden=false;
    byId("identity-fields").hidden=byId("identity-fields").disabled=editingProfile;
    byId("challenge").hidden=field("code").disabled=!joining;
    field("password").autocomplete=joining?"new-password":"current-password";
    byId("preferences").hidden=mode==="login";
    for(const box of byId("preferences").querySelectorAll("fieldset")) box.disabled=mode==="login";
    byId("account-submit").textContent=editingProfile?"Save preferences":joining?"Verify and create account":"Sign in";
    byId("account-submit").disabled=joining&&!delivery;
    byId("send-code").disabled=!delivery;
    byId("account-switch").hidden=editingProfile;
    byId("account-switch").textContent=joining?"Sign in instead":"Create account";
    byId("remove-account").open=false;
    byId("sign-out").hidden=byId("remove-account").hidden=!editingProfile;
    byId("verified-email").textContent=editingProfile?accountData.email+" · Verified":"";
    profilePage.querySelector("h1").textContent=editingProfile?accountData.profile.name+"’s travel style":"Your travel style";
    if (editingProfile) {
        for(const [key,value] of Object.entries(accountData.profile))
            if (field(key)) field(key).value=Array.isArray(value)?value.join(", "):value??"";
    }
    syncTags();
    profileStatus.textContent=editingProfile?"Changes apply to future trips.":(delivery?
        "Guest trips stay in this browser session, separate from account trips.":
        "Email delivery is unavailable. New registrations are paused. Existing accounts can still sign in.");
}
async function loadProfile(){
    const ticket=loadNumber;
    accountForm.hidden=byId("sign-out").hidden=byId("remove-account").hidden=true;
    profileStatus.textContent="Loading profile…";
    try {
        const result=await exchange("/sample/account");
        if (ticket!==loadNumber) return;
        accountData=result.account;
        delivery=result.delivery;
        setMode(accountData?"profile":"login");
    } catch {
        profileStatus.textContent="Accounts are unavailable on this server. Your current trip is unchanged.";
        historyElement("button","Try again",profileStatus).onclick=loadProfile;
    }
}
byId("account-switch").onclick=()=>{
    if (profileChanged && !confirm("Clear the form and switch?")) return;
    setMode(accountMode==="login"?"register":"login");
};
async function accountRequest(action,payload){
    if (saving) return;
    if (action!=="profile" && action!=="code" && (selected?.token || (selected&&!selected.version) ||
        messageInput.value.trim() || pendingEdit || (interviewDraft&&!editing) || (action==="logout"&&profileChanged))
        && !confirm("Changing accounts will close this session and discard unsaved changes. Continue?")) return;
    saving=true;
    profileStatus.textContent="Please wait…";
    profileStatus.scrollIntoView({block:"nearest"});
    accountForm.inert=true;
    try {
        const result=await exchange("/sample/account/"+action,payload);
        if (action==="code") {profileStatus.textContent=result.message;return;}
        if (action==="profile") {
            accountData=result;
            setMode("profile");
            profileStatus.textContent="Preferences saved for future trips.";
            profileStatus.scrollIntoView({block:"nearest"});
            return;
        }
        profileChanged=false;
        identityChanges?.postMessage("changed");
        resetPlanner();
        location.reload();
    } catch(error) {
        profileStatus.textContent=error.message;
        if (action==="delete") byId("delete-form").reset();
    } finally {saving=false;accountForm.inert=false;}
}
byId("send-code").onclick=()=>{
    if (field("email").reportValidity()) accountRequest("code",{email:field("email").value});
};
byId("sign-out").onclick=()=>accountRequest("logout",{});
byId("delete-form").onsubmit=e=>{
    e.preventDefault();
    accountRequest("delete",Object.fromEntries(new FormData(e.target)));
};
accountForm.onsubmit=e=>{
    e.preventDefault();
    const values=Object.fromEntries(new FormData(accountForm));
    const {email,password,remember,code,...profile}=values;
    const payload=accountMode==="profile"?{version:accountData.version}:{email,password,remember:Boolean(remember)};
    if(accountMode!=="login") {
        profile.interests=readInterests();
        if (!profile.interests.length || profile.interests.length>5) {
            profileStatus.textContent="Choose one to five interests.";return;
        }
        profile.currency=profile.currency.toUpperCase();
        profile.budget_style ||= null;
        profile.pace ||= null;
        payload.profile=profile;
        if(accountMode==="register") payload.code=code;
    }
    accountRequest(accountMode,payload);
};
const identityChanges = typeof BroadcastChannel === "function" ? new BroadcastChannel("trotters-account") : null;
if (identityChanges) identityChanges.onmessage = () => {
    // Never leave a former owner's itinerary displayed after an account change.
    rememberTrip(null);
    document.body.inert = true;
    document.body.replaceChildren("Your account changed in another tab. Reload to continue.");
    if (!dirty() && !saving) location.reload();
};
resumeSelection();
