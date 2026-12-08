
"use strict";

const $ = (id) => document.getElementById(id);

const themeButton = $("theme-toggle");
const themeIcon = $("theme-icon");

const connectionStatus = $("connection-status");
const connectionDot = $("connection-dot");

const sidebarDeviceStatus = $("sidebar-device-status");
const sidebarDeviceDot = $("sidebar-device-dot");

const downloadForm = $("download-form");
const downloadUrl = $("download-url");
const formMessage = $("form-message");

const API = "/api/phone/downloads";
const POLL_INTERVAL_MS = 4000;

let refreshInProgress = false;

// ==========================================
// THEME
// ==========================================

function updateThemeIcon() {
    if (!themeIcon) return;

    themeIcon.textContent =
        document.body.classList.contains("light") ? "☼" : "☾";
}

try {
    if (localStorage.getItem("phone-station-theme") === "light") {
        document.body.classList.add("light");
    }
} catch (_) {}

updateThemeIcon();

if (themeButton) {
    themeButton.addEventListener("click", () => {
        document.body.classList.toggle("light");

        try {
            localStorage.setItem(
                "phone-station-theme",
                document.body.classList.contains("light") ? "light" : "dark"
            );
        } catch (_) {}

        updateThemeIcon();
    });
}

// ==========================================
// DATE
// ==========================================

function updateDate() {
    const now = new Date();

    const shortDate = now.toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });

    const fullDate = now.toLocaleDateString("en-IN", {
        weekday: "long",
        day: "numeric",
        month: "long",
        year: "numeric"
    });

    if ($("current-date")) {
        $("current-date").textContent = shortDate;
    }

    if ($("welcome-date")) {
        $("welcome-date").textContent = fullDate;
    }
}

updateDate();

// ==========================================
// CONNECTION STATUS
// ==========================================

function setConnectionStatus(online) {
    if (connectionStatus) {
        connectionStatus.textContent = online
            ? "Development server online"
            : "Server unavailable";
    }

    if (sidebarDeviceStatus) {
        sidebarDeviceStatus.textContent = online
            ? "PC dashboard connected"
            : "Not connected";
    }

    if (connectionDot) {
        connectionDot.classList.toggle("online", online);
    }

    if (sidebarDeviceDot) {
        sidebarDeviceDot.classList.toggle("online", online);
    }
}

async function checkServer() {
    try {
        const response = await fetch("/api/health", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Health check failed");
        }

        const data = await response.json();

        setConnectionStatus(data.status === "online");

        return data.status === "online";

    } catch (error) {
        setConnectionStatus(false);
        return false;
    }
}

// ==========================================
// MESSAGE
// ==========================================

function showMessage(message, type = "") {
    if (!formMessage) return;

    formMessage.textContent = message;
    formMessage.className = "form-message";

    if (type) {
        formMessage.classList.add(type);
    }
}

// ==========================================
// FORMATTING
// ==========================================

function formatBytes(value) {
    const bytes = Number(value) || 0;

    if (bytes < 1024) {
        return `${bytes.toFixed(0)} B`;
    }

    const units = ["KB", "MB", "GB", "TB"];

    let amount = bytes / 1024;
    let index = 0;

    while (amount >= 1024 && index < units.length - 1) {
        amount /= 1024;
        index++;
    }

    return `${amount.toFixed(amount >= 100 ? 0 : 1)} ${units[index]}`;
}

function formatSpeed(value) {
    return `${formatBytes(value)}/s`;
}

function formatDate(value) {
    if (!value) return "";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return String(value);
    }

    return date.toLocaleString("en-IN", {
        dateStyle: "medium",
        timeStyle: "short"
    });
}

function safeFilename(download) {
    if (download.filename && String(download.filename).trim()) {
        return String(download.filename);
    }

    try {
        const pathname = new URL(download.url).pathname;
        const lastPart = pathname.split("/").filter(Boolean).pop();

        return lastPart || "Untitled download";

    } catch (_) {
        return "Untitled download";
    }
}

// ==========================================
// SAFE HTML ELEMENT CREATION
// ==========================================

function createTextElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    element.textContent = text;

    return element;
}

// ==========================================
// DOWNLOAD CARD
// ==========================================

function createDownloadCard(download, isHistory) {
    const card = document.createElement("article");
    card.className = "download-card";

    const top = document.createElement("div");
    top.className = "download-card-top";

    const titleWrap = document.createElement("div");
    titleWrap.style.minWidth = "0";

    const title = createTextElement(
        "h3",
        "download-file-name",
        safeFilename(download)
    );

    titleWrap.appendChild(title);

    const url = createTextElement(
        "p",
        "download-url-text",
        download.url || ""
    );

    url.title = download.url || "";

    titleWrap.appendChild(url);

    const status = createTextElement(
        "span",
        `download-status ${download.status || "queued"}`,
        download.status || "unknown"
    );

    top.append(titleWrap, status);
    card.appendChild(top);

    const downloadedBytes = Number(download.downloaded_bytes) || 0;
const totalBytes = Number(download.total_bytes) || 0;

let progress = 0;

if (totalBytes > 0) {
    progress = (downloadedBytes / totalBytes) * 100;
}

if (download.status === "completed") {
    progress = 100;
}

progress = Math.max(0, Math.min(100, progress));

    if (!isHistory) {
        const track = document.createElement("div");
        track.className = "download-progress-track";

        const fill = document.createElement("div");
        fill.className = "download-progress-fill";

        fill.style.width = `${progress}%`;

        track.appendChild(fill);
        card.appendChild(track);
    }

    const meta = document.createElement("div");
    meta.className = "download-card-meta";

    if (Number(download.total_bytes) > 0) {
        meta.appendChild(
            createTextElement(
                "span",
                "",
                `${formatBytes(download.downloaded_bytes)} / ${formatBytes(download.total_bytes)} (${progress.toFixed(1)}%)`
            )
        );
    } else {
        meta.appendChild(
            createTextElement(
                "span",
                "",
                isHistory
                    ? "Transfer details unavailable"
                    : "Waiting for phone download engine"
            )
        );
    }

    if (!isHistory && Number(download.speed_bytes) > 0) {
        meta.appendChild(
            createTextElement(
                "span",
                "",
                formatSpeed(download.speed_bytes)
            )
        );
    }

    const dateValue = download.completed_at || download.created_at;

    if (dateValue) {
        meta.appendChild(
            createTextElement("span", "", formatDate(dateValue))
        );
    }

    card.appendChild(meta);

    return card;
}

// ==========================================
// RENDER DOWNLOAD LISTS
// ==========================================

function renderList(containerId, emptyId, items, history = false) {
    const container = $(containerId);
    const empty = $(emptyId);

    if (!container || !empty) return;

    container.replaceChildren();

    empty.hidden = items.length > 0;
    container.hidden = items.length === 0;

    for (const item of items) {
        container.appendChild(createDownloadCard(item, history));
    }
}

function renderDownloads(downloads) {
    const activeStatuses = [
        "queued",
        "downloading",
        "paused"
    ];

    const historyStatuses = [
        "completed",
        "failed",
        "cancelled"
    ];

    const active = downloads.filter(item =>
        activeStatuses.includes(String(item.status).toLowerCase())
    );

    const history = downloads.filter(item =>
        historyStatuses.includes(String(item.status).toLowerCase())
    );

    const running = downloads.filter(item =>
        String(item.status).toLowerCase() === "downloading"
    );

    const completed = downloads.filter(item =>
        String(item.status).toLowerCase() === "completed"
    );

    const totalSpeed = running.reduce(
        (sum, item) => sum + (Number(item.speed_bytes) || 0),
        0
    );

    if ($("queue-count")) {
        $("queue-count").textContent = String(active.length);
    }

    if ($("active-count")) {
        $("active-count").textContent = String(running.length);
    }

    if ($("completed-count")) {
        $("completed-count").textContent = String(completed.length);
    }

    if ($("download-speed")) {
        $("download-speed").textContent = formatSpeed(totalSpeed);
    }

    // Phone storage will be connected through a future phone-side API.
    if ($("storage-used")) {
        $("storage-used").textContent = "—";
    }

    renderList(
        "active-download-list",
        "active-empty",
        active,
        false
    );

    renderList(
        "history-download-list",
        "history-empty",
        history,
        true
    );
}

// ==========================================
// GET DOWNLOAD QUEUE
// ==========================================

async function refreshDownloads() {
    if (refreshInProgress) return;

    refreshInProgress = true;

    try {
        const response = await fetch(API, {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error(`Queue request failed (${response.status})`);
        }

        const data = await response.json();

        if (!data.success || !Array.isArray(data.downloads)) {
            throw new Error("Unexpected queue response");
        }

        renderDownloads(data.downloads);

    } catch (error) {
        console.error("Could not refresh download queue:", error);

    } finally {
        refreshInProgress = false;
    }
}

// ==========================================
// DELETE DOWNLOAD RECORD
// ==========================================

async function deleteDownload(downloadId, button) {
    if (!downloadId) return;

    if (!window.confirm("Remove this download record from the queue?")) {
        return;
    }

    button.disabled = true;

    try {
        const response = await fetch(
            `${API}/${encodeURIComponent(downloadId)}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(
                data.error || "Could not remove download record."
            );
        }

        showMessage("Download record removed.", "success");

        await refreshDownloads();

    } catch (error) {
        showMessage(
            error.message || "Could not remove download record.",
            "error"
        );

        button.disabled = false;
    }
}


// ==========================================
// ADD DOWNLOAD TO ANDROID PHONE
// ==========================================

if (downloadForm && downloadUrl) {
    downloadForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const urlValue = downloadUrl.value.trim();

        let parsedUrl;

        try {
            parsedUrl = new URL(urlValue);
        } catch (_) {
            showMessage("Please enter a valid download URL.", "error");
            return;
        }

        if (!["http:", "https:"].includes(parsedUrl.protocol)) {
            showMessage(
                "Only HTTP and HTTPS links are supported.",
                "error"
            );
            return;
        }

        const submitButton = downloadForm.querySelector(
            'button[type="submit"]'
        );

        if (submitButton) {
            submitButton.disabled = true;
        }

        showMessage("Sending download request to Android…");

        try {
            const response = await fetch("/api/phone/downloads", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    url: urlValue
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(
                    data.error || "Android could not start the download."
                );
            }

            downloadForm.reset();

            showMessage(
                "Download successfully sent to your Android phone!",
                "success"
            );

            console.log("Android download ID:", data.download_id);

        } catch (error) {
            showMessage(
                error.message || "Could not contact Android.",
                "error"
            );

        } finally {
            if (submitButton) {
                submitButton.disabled = false;
            }
        }
    });
}


// ==========================================
// START APPLICATION
// ==========================================

checkServer();
refreshDownloads();

window.setInterval(checkServer, 10000);
window.setInterval(refreshDownloads, POLL_INTERVAL_MS);
