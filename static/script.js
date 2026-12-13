
document.addEventListener("DOMContentLoaded", function () {

    // ==================================================
    // 1. GET ELEMENTS
    // ==================================================

    const form = document.getElementById("chatForm");
    const input = document.getElementById("userInput");
    const chatBox = document.getElementById("chatMessages");
    const sendButton = document.getElementById("sendButton");
    const typingIndicator = document.getElementById("typingIndicator");
    const historyContainer = document.getElementById("chatHistoryList");

    if (!form || !input || !chatBox) {
        console.error("Chat elements not found.");
        return;
    }

    // ==================================================
    // 2. MARKDOWN CONFIGURATION
    // ==================================================

    if (window.marked) {
        marked.setOptions({
            gfm: true,
            breaks: false
        });
    }

    // ==================================================
    // 3. MERMAID CONFIGURATION
    // ==================================================

    if (window.mermaid) {
        mermaid.initialize({
            startOnLoad: false,
            theme: "default",
            securityLevel: "strict",
            flowchart: {
                useMaxWidth: true,
                htmlLabels: false,
                curve: "basis"
            }
        });
    }

    // ==================================================
    // 4. SCROLL
    // ==================================================

    function scrollToBottom() {
        chatBox.scrollTo({
            top: chatBox.scrollHeight,
            behavior: "smooth"
        });
    }

    // ==================================================
    // 5. NORMALIZE MARKDOWN
    // ==================================================

    function normalizeMarkdown(content) {

        let text = String(content || "")
            .replace(/\r\n/g, "\n")
            .replace(/\r/g, "\n")
            .replace(/^\uFEFF/, "")
            .trim();

        // Remove accidental bold around headings.
        text = text.replace(
            /^\s*\*\*(#{1,6}\s+.*?)\*\*\s*$/gm,
            "$1"
        );

        // Remove accidental bold around table rows.
        text = text.replace(
            /^\s*\*\*(\|.*\|)\*\*\s*$/gm,
            "$1"
        );

        // Remove excessive blank lines.
        text = text.replace(/\n{3,}/g, "\n\n");

        return text.trim();
    }

    // ==================================================
    // 6. USER MESSAGE
    // ==================================================

    function addUserMessage(message) {

        const wrapper = document.createElement("div");
        wrapper.className = "user-message message";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "👤";

        const content = document.createElement("div");
        content.className = "message-content";
        content.textContent = message;

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        chatBox.appendChild(wrapper);

        scrollToBottom();
    }

    // ==================================================
    // 7. ERROR MESSAGE
    // ==================================================

    function addErrorMessage(message) {

        const wrapper = document.createElement("div");
        wrapper.className = "ai-message message";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "⚠️";

        const content = document.createElement("div");
        content.className = "message-content";
        content.textContent = message;

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        chatBox.appendChild(wrapper);

        scrollToBottom();
    }

    // ==================================================
    // 8. MARKDOWN RENDERING
    // ==================================================

    function renderMarkdown(content) {

        const cleaned = normalizeMarkdown(content);

        if (!window.marked) {

            const paragraph = document.createElement("p");
            paragraph.textContent = cleaned;

            return paragraph;
        }

        const rawHTML = marked.parse(cleaned);

        if (window.DOMPurify) {

            const safeHTML = DOMPurify.sanitize(rawHTML, {
                USE_PROFILES: {
                    html: true
                }
            });

            const template = document.createElement("template");
            template.innerHTML = safeHTML;

            return template.content;
        }

        const fallback = document.createElement("div");
        fallback.textContent = cleaned;

        return fallback;
    }

    // ==================================================
    // 9. FORMAT HEADINGS
    // ==================================================

    function formatHeadings(container) {

        container.querySelectorAll(
            "h1, h2, h3, h4"
        ).forEach(function (heading) {

            heading.classList.add("chat-section-heading");

            const text = heading.textContent.toLowerCase();

            if (
                text.includes("difference") ||
                text.includes("comparison")
            ) {
                heading.classList.add("difference-heading");
            }

            if (text.includes("similarit")) {
                heading.classList.add("similarity-heading");
            }

            if (
                text.includes("important") ||
                text.includes("note") ||
                text.includes("warning")
            ) {
                heading.classList.add("important-heading");
            }
        });
    }

    // ==================================================
    // 10. RESPONSIVE TABLES
    // ==================================================

    function formatTables(container) {

        container.querySelectorAll("table").forEach(function (table) {

            if (
                table.parentElement &&
                table.parentElement.classList.contains("table-responsive")
            ) {
                return;
            }

            const wrapper = document.createElement("div");
            wrapper.className = "table-responsive";

            table.parentNode.insertBefore(wrapper, table);
            wrapper.appendChild(table);

            table.classList.add("career-table");
        });
    }

    // ==================================================
    // 11. FORMAT LISTS
    // ==================================================

    function formatLists(container) {

        container.querySelectorAll("ul, ol").forEach(function (list) {

            list.classList.add("chat-list");

            if (list.tagName === "OL") {
                list.classList.add("numbered-list");
            }
        });
    }

    // ==================================================
    // 12. CLEAN RENDERED CONTENT
    // ==================================================

    function cleanRenderedContent(container) {

        container.querySelectorAll(
            "p, li, td, th"
        ).forEach(function (element) {

            element.childNodes.forEach(function (node) {

                if (node.nodeType !== Node.TEXT_NODE) {
                    return;
                }

                node.textContent = node.textContent.replace(
                    /^\s{0,3}#{1,6}\s+/g,
                    ""
                );
            });
        });
    }

    // ==================================================
    // 13. MERMAID DIAGRAMS
    // ==================================================

    async function renderMermaid(container) {

        if (!window.mermaid) return;

        const codeBlocks = container.querySelectorAll(
            "pre code.language-mermaid, pre code.lang-mermaid"
        );

        codeBlocks.forEach(function (code) {

            const diagram = document.createElement("div");

            diagram.className = "mermaid career-diagram";
            diagram.textContent = code.textContent;

            code.parentElement.replaceWith(diagram);
        });

        const diagrams = container.querySelectorAll(
            ".mermaid:not([data-processed])"
        );

        if (diagrams.length) {

            try {

                await mermaid.run({
                    nodes: diagrams
                });

            } catch (error) {

                console.error("Mermaid error:", error);

                diagrams.forEach(function (diagram) {

                    diagram.textContent =
                        "Unable to display this diagram.";

                    diagram.classList.add("diagram-error");
                });
            }
        }
    }

    // ==================================================
    // 14. CHARTS
    // ==================================================

    function renderCharts(container) {

        if (!window.Chart) return;

        const blocks = container.querySelectorAll(
            "pre code.language-chart, pre code.language-chartjs"
        );

        blocks.forEach(function (code) {

            try {

                const config = JSON.parse(code.textContent);

                const canvas = document.createElement("canvas");
                const wrapper = document.createElement("div");

                wrapper.className = "career-chart";
                wrapper.appendChild(canvas);

                code.parentElement.replaceWith(wrapper);

                new Chart(canvas, config);

            } catch (error) {

                console.error("Chart error:", error);

                code.parentElement.textContent =
                    "Unable to display this chart.";
            }
        });
    }

    // ==================================================
    // 15. RENDER MESSAGE CONTENT
    // ==================================================

    async function renderMessageContent(container, content) {

        const renderedContent = renderMarkdown(content);

        container.appendChild(renderedContent);

        cleanRenderedContent(container);
        formatHeadings(container);
        formatTables(container);
        formatLists(container);

        renderCharts(container);

        await renderMermaid(container);
    }

    // ==================================================
    // 16. AI MESSAGE
    // ==================================================

    async function addAIMessage(content) {

        const wrapper = document.createElement("div");
        wrapper.className = "ai-message message";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "🤖";

        const messageContent = document.createElement("div");
        messageContent.className = "message-content";

        await renderMessageContent(
            messageContent,
            content
        );

        wrapper.appendChild(avatar);
        wrapper.appendChild(messageContent);

        chatBox.appendChild(wrapper);

        scrollToBottom();
    }

    // ==================================================
    // 17. RETRIEVED RAG CONTENT
    // ==================================================

    async function addRetrievedContent(sources) {

        if (!sources || !Array.isArray(sources) || !sources.length) {
            return;
        }

        const wrapper = document.createElement("div");
        wrapper.className = "ai-message message retrieved-message";

        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "📚";

        const content = document.createElement("div");
        content.className = "message-content";

        const title = document.createElement("div");
        title.className = "retrieved-content-title";
        title.textContent = "📚 Retrieved Knowledge";

        content.appendChild(title);

        sources.forEach(function (source, index) {

            const sourceCard = document.createElement("div");
            sourceCard.className = "retrieved-content";

            const sourceTitle = document.createElement("strong");

            sourceTitle.textContent =
                source.filename ||
                source.title ||
                `Knowledge Source ${index + 1}`;

            const sourceText = document.createElement("p");

            sourceText.textContent =
                typeof source === "string"
                    ? source
                    : source.text ||
                      source.content ||
                      source.description ||
                      "";

            sourceCard.appendChild(sourceTitle);
            sourceCard.appendChild(sourceText);

            content.appendChild(sourceCard);
        });

        wrapper.appendChild(avatar);
        wrapper.appendChild(content);

        chatBox.appendChild(wrapper);

        scrollToBottom();
    }

    // ==================================================
    // 18. TYPING INDICATOR
    // ==================================================

    function showTyping() {

        if (typingIndicator) {
            typingIndicator.style.display = "flex";
        }
    }

    function hideTyping() {

        if (typingIndicator) {
            typingIndicator.style.display = "none";
        }
    }

    // ==================================================
    // 19. LOADING
    // ==================================================

    function setLoading(loading) {

        if (sendButton) {

            sendButton.disabled = loading;
            sendButton.style.opacity = loading ? "0.6" : "1";
        }

        input.disabled = loading;
    }

    // ==================================================
    // 20. CHAT HISTORY
    // ==================================================

    async function refreshChatHistory() {
        // Retained for compatibility.
    }

    window.refreshChatHistory = refreshChatHistory;

    // ==================================================
    // 21. SEND MESSAGE
    // ==================================================

    async function sendMessage(selectedQuestion = null) {

        const question = (
            selectedQuestion !== null
                ? selectedQuestion
                : input.value
        ).trim();

        if (
            !question ||
            (sendButton && sendButton.disabled)
        ) {
            return;
        }

        addUserMessage(question);

        input.value = "";

        showTyping();
        setLoading(true);

        try {

            const response = await fetch("/chat", {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    question: question
                })
            });

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.error || "Unable to process your question."
                );
            }

            console.log("CHAT API RESPONSE:", data);

            const answer = data.answer || data.response || "";

            console.log("RAW AI RESPONSE:", answer);

            await addAIMessage(
                answer || "No answer received."
            );

            // Support separately returned RAG sources.
            // Actual Flask response field names must match
            // one of these supported properties.
            const sources =
                data.sources ||
                data.retrieved_documents ||
                data.retrieved ||
                data.documents ||
                [];

            if (Array.isArray(sources) && sources.length) {
                await addRetrievedContent(sources);
            }

            if (data.chat_id) {

                chatBox.dataset.chatId = String(data.chat_id);

                if (historyContainer) {

                    addHistoryItem(
                        data.chat_id,
                        question,
                        answer
                    );
                }
            }

        } catch (error) {

            console.error("Chat error:", error);
            addErrorMessage(error.message);

        } finally {

            hideTyping();
            setLoading(false);
            input.focus();
        }
    }

    window.sendMessage = sendMessage;

    // ==================================================
    // 22. ADD HISTORY ITEM
    // ==================================================

    function addHistoryItem(chatId, question, answer) {

        if (!historyContainer) return;

        const empty = historyContainer.querySelector(".empty-history");

        if (empty) {
            empty.remove();
        }

        const wrapper = document.createElement("div");
        wrapper.className = "history-item-wrapper";
        wrapper.dataset.chatId = chatId;

        const historyButton = document.createElement("button");

        historyButton.type = "button";
        historyButton.className = "history-item";
        historyButton.dataset.chatId = chatId;
        historyButton.dataset.question = question;
        historyButton.dataset.answer = answer;

        const icon = document.createElement("span");

        icon.className = "history-icon";
        icon.textContent = "💬";

        const title = document.createElement("span");

        title.className = "history-title";
        title.textContent = question;

        historyButton.appendChild(icon);
        historyButton.appendChild(title);

        historyButton.addEventListener("click", function () {

            if (typeof window.restoreChat === "function") {
                window.restoreChat(historyButton);
            }
        });

        const deleteButton = document.createElement("button");

        deleteButton.type = "button";
        deleteButton.className = "delete-chat-btn";
        deleteButton.dataset.chatId = chatId;
        deleteButton.title = "Delete conversation";
        deleteButton.setAttribute(
            "aria-label",
            "Delete conversation"
        );
        deleteButton.textContent = "🗑️";

        wrapper.appendChild(historyButton);
        wrapper.appendChild(deleteButton);

        historyContainer.prepend(wrapper);
    }

    // ==================================================
    // 23. FORM SUBMISSION
    // ==================================================

    form.addEventListener("submit", function (event) {

        event.preventDefault();
        sendMessage();
    });

    // ==================================================
    // 24. ENTER KEY
    // ==================================================

    input.addEventListener("keydown", function (event) {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();
            sendMessage();
        }
    });

    // ==================================================
    // 25. POPULAR QUESTIONS
    // ==================================================

    document.querySelectorAll(".question[data-question]")
        .forEach(function (button) {

            button.addEventListener("click", function () {

                const question = button.dataset.question;

                if (question) {
                    sendMessage(question);
                }
            });
        });

    // ==================================================
    // 26. INITIALIZATION
    // ==================================================

    scrollToBottom();

    console.log(
        "JNTUH UCEW AI College Support Chat Loaded Successfully"
    );

});
