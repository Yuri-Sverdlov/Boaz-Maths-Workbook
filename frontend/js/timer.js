// Таймер
let timerInterval = null;
let timeLeft = 0;
let timerDuration = 5;
let isTimerRunning = false;

// DOM элементы
const timerEnabledCheckbox = document.getElementById('timer-enabled');
const timerControls = document.getElementById('timer-controls');
const timerSlider = document.getElementById('timer-slider');
const timerValue = document.getElementById('timer-value');
const timerDisplay = document.getElementById('timer-display');
const timerBar = document.getElementById('timer-bar');
const timerSeconds = document.getElementById('timer-seconds');

// Инициализация таймера
function initTimer() {
    timerEnabledCheckbox.addEventListener('change', toggleTimer);
    timerSlider.addEventListener('input', updateTimerDuration);
}

// Включение/выключение таймера
function toggleTimer() {
    const isEnabled = timerEnabledCheckbox.checked;
    
    if (isEnabled) {
        timerControls.style.display = 'block';
        timerDisplay.style.display = 'block';
        startTimer();
    } else {
        timerControls.style.display = 'none';
        timerDisplay.style.display = 'none';
        stopTimer();
    }
}

// Обновление длительности таймера
function updateTimerDuration() {
    timerDuration = parseInt(timerSlider.value);
    timerValue.textContent = timerDuration;
    
    if (isTimerRunning) {
        stopTimer();
        startTimer();
    }
}

// Запуск таймера
function startTimer() {
    if (!timerEnabledCheckbox.checked) return;
    
    stopTimer(); // Останавливаем предыдущий таймер если есть
    
    timeLeft = timerDuration;
    isTimerRunning = true;
    updateTimerBar();
    
    timerInterval = setInterval(() => {
        timeLeft -= 0.1;
        updateTimerBar();
        
        if (timeLeft <= 0) {
            timerExpired();
        }
    }, 100);
}

// Остановка таймера
function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
    isTimerRunning = false;
}

// Обновление полосы таймера
function updateTimerBar() {
    const percentage = (timeLeft / timerDuration) * 100;
    timerBar.style.width = `${Math.max(0, percentage)}%`;
    if (timerSeconds) timerSeconds.textContent = Math.ceil(Math.max(0, timeLeft));
}

// Истечение времени таймера
function timerExpired() {
    stopTimer();
    
    // Автоматически считаем как неправильный ответ
    if (typeof submitAnswer === 'function') {
        // Создаём фиктивный клик для выбора неправильного ответа
        const submitBtn = document.getElementById('submit-btn');
        if (submitBtn && !submitBtn.disabled) {
            // Если есть выбранный ответ — отправляем его
            submitAnswer();
        } else {
            // Иначе нужно отправить ответ с фиктивным значением
            handleTimeout();
        }
    }
}

// Обработка таймаута (когда время истекло без выбора)
async function handleTimeout() {
    const resultDisplay = document.getElementById('result-display');
    const resultIcon = document.getElementById('result-icon');
    
    resultDisplay.style.display = 'block';
    resultIcon.textContent = '⏱️ Время вышло!';
    
    // Подсвечиваем правильный ответ
    const buttons = document.querySelectorAll('.option-btn');
    buttons.forEach(btn => {
        const value = parseInt(btn.dataset.value);
        if (window.currentExample && value === window.currentExample.correct_answer) {
            btn.classList.add('correct');
        }
    });
    
    // Отправляем на сервер как неправильный ответ
    try {
        const timerLimit = parseInt(timerSlider.value);
        
        await fetch('/api/answer', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                example_id: window.currentExample?.example_id || 'timeout',
                selected_answer: -1, // Отрицательное значение для таймаута
                time_spent_ms: timerLimit * 1000,
                timer_enabled: true,
                timer_limit_sec: timerLimit
            })
        });
    } catch (error) {
        console.error('Ошибка отправки таймаута:', error);
    }
    
    // Через 2 секунды загружаем новый пример
    setTimeout(() => {
        if (typeof loadNewExample === 'function') {
            loadNewExample();
        }
    }, 2000);
}

// Сброс таймера (вызывается при загрузке нового примера)
function resetTimer() {
    if (timerEnabledCheckbox.checked) {
        startTimer();
    }
}

// Запускаем инициализацию
initTimer();