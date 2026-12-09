function getCookie(name) {
    const cookies = document.cookie.split(";");
    for (const cookie of cookies) {
        const [key, ...value] = cookie.trim().split("=");
        if (key === name) {
            return decodeURIComponent(value.join("="));
        }
    }
    return null;
}

async function sendPost(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-CSRFToken": getCookie("csrftoken"),
            "X-Requested-With": "XMLHttpRequest"
        },
        body: new URLSearchParams(data)
    });
    const result = await response.json();
    if (!response.ok) {
        throw new Error(result.error || "Ошибка запроса");
    }
    return result;
}

document.querySelectorAll(".vote-block").forEach(block => {
    block.querySelectorAll(".vote-button").forEach(button => {
        button.addEventListener("click", async () => {
            const buttons = block.querySelectorAll(".vote-button");
            buttons.forEach(item => item.disabled = true);
            try {
                const result = await sendPost(block.dataset.voteUrl, {
                    question_id: block.dataset.targetId,
                    answer_id: block.dataset.targetId,
                    value: button.dataset.value
                });
                block.querySelector(".vote-rating").textContent = result.rating;
                buttons.forEach(item => {
                    item.classList.remove("text-success", "text-danger");
                    item.classList.add("text-black");

                    if (Number(item.dataset.value) === result.user_vote) {
                        item.classList.remove("text-black");
                        item.classList.add(
                            result.user_vote === 1 ? "text-success" : "text-danger"
                        );
                    }
                });
            } catch (error) {
                alert(error.message);
            } finally {
                buttons.forEach(item => item.disabled = false);
            }
        });
    });
});

document.querySelectorAll(".correct-button").forEach(button => {
    button.addEventListener("click", async () => {
        button.disabled = true;
        try {
            const result = await sendPost(button.dataset.url, {
                question_id: button.dataset.questionId,
                answer_id: button.dataset.answerId
            });
            button.classList.toggle("btn-success", result.is_correct);
            button.classList.toggle("btn-outline-success", !result.is_correct);
            button.textContent = result.is_correct
                ? "Ответ правильный"
                : "Отметить правильным";
            const card = button.closest(".card");
            card.classList.toggle("border-success", result.is_correct);
            let badge = card.querySelector(".correct-badge");
            if (result.is_correct && !badge) {
                badge = document.createElement("span");
                badge.className = "badge text-bg-success correct-badge";
                badge.textContent = "Автор отметил этот ответ как правильный";
                card.querySelector(".card-body strong").after(badge);
            } else if (!result.is_correct && badge) {
                badge.remove();
            }
        } catch (error) {
            alert(error.message);
        } finally {
            button.disabled = false;
        }
    });
});