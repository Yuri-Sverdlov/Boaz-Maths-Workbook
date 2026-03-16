// Глобальные переменные
let currentExample = null;
let selectedAnswer = null;
let activeFilters = [];
let streak = 0;
let exampleStartTime = null;
let correctCount = 0;
let totalCount = 0;
let rewardSettings = [];
let soundEnabled = true;

// Web Audio API для звуков
const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

function playTone(frequency, duration, type = 'sine', volume = 0.3) {
    const oscillator = audioCtx.createOscillator();
    const gainNode = audioCtx.createGain();
    oscillator.connect(gainNode);
    gainNode.connect(audioCtx.destination);
    oscillator.type = type;
    oscillator.frequency.setValueAtTime(frequency, audioCtx.currentTime);
    gainNode.gain.setValueAtTime(volume, audioCtx.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
    oscillator.start(audioCtx.currentTime);
    oscillator.stop(audioCtx.currentTime + duration);
}

function playCorrectSound() {
    if (!soundEnabled) return;
    playTone(523, 0.15); // C5
    setTimeout(() => playTone(659, 0.15), 120); // E5
    setTimeout(() => playTone(784, 0.25), 240); // G5
}

function playWrongSound() {
    if (!soundEnabled) return;
    playTone(300, 0.15, 'sawtooth', 0.2);
    setTimeout(() => playTone(220, 0.3, 'sawtooth', 0.2), 150);
}

function playRewardSound(level) {
    if (!soundEnabled) return;
    if (level >= 10) {
        // Взрыв звёзд — быстрая восходящая гамма
        [523, 587, 659, 698, 784, 880, 988, 1047].forEach((f, i) => {
            setTimeout(() => playTone(f, 0.15, 'sine', 0.4), i * 80);
        });
    } else if (level >= 5) {
        // Фейерверк — трезвучие
        playTone(523, 0.3, 'sine', 0.4);
        setTimeout(() => playTone(659, 0.3, 'sine', 0.4), 100);
        setTimeout(() => playTone(784, 0.5, 'sine', 0.4), 200);
    } else {
        // Конфетти — два бодрых звука
        playTone(659, 0.2, 'sine', 0.35);
        setTimeout(() => playTone(784, 0.3, 'sine', 0.35), 180);
    }
}

// DOM элементы
const expressionEl = document.getElementById('expression');
const optionsSection = document.getElementById('options-section');
const submitBtn = document.getElementById('submit-btn');
const filterBtns = document.querySelectorAll('.filter-btn');
const operationSelect = document.getElementById('operation-select');
const streakEl = document.getElementById('streak-count');
const correctCountEl = document.getElementById('correct-count');
const totalCountEl = document.getElementById('total-count');
const resultDisplay = document.getElementById('result-display');
const resultIcon = document.getElementById('result-icon');

// Инициализация
async function init() {
    setupEventListeners();
    await loadRewardSettings();
    await loadNewExample();
}

// Загрузка настроек поощрений
async function loadRewardSettings() {
    try {
        const response = await fetch('/api/settings/rewards');
        const settings = await response.json();
        rewardSettings = settings.levels || [];
        soundEnabled = settings.sound_enabled;
    } catch (e) {
        rewardSettings = [
            { streak_threshold: 2, animation: 'confetti' },
            { streak_threshold: 5, animation: 'fireworks' },
            { streak_threshold: 10, animation: 'star_explosion' }
        ];
    }
}

// Настройка обработчиков событий
function setupEventListeners() {
    // Фильтры чисел
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            btn.classList.toggle('active');
            updateActiveFilters();
            loadNewExample();
        });
    });

    // Выбор операции
    operationSelect.addEventListener('change', () => {
        loadNewExample();
    });

    // Кнопка ответа
    submitBtn.addEventListener('click', submitAnswer);
}

// Обновление активных фильтров
function updateActiveFilters() {
    activeFilters = Array.from(filterBtns)
        .filter(btn => btn.classList.contains('active'))
        .map(btn => parseInt(btn.dataset.number));
}

// Загрузка нового примера
async function loadNewExample() {
    try {
        const operation = operationSelect.value;
        const filtersParam = activeFilters.length > 0 
            ? activeFilters.map(f => `filters=${f}`).join('&') 
            : '';
        
        const url = `/api/example?operation=${operation}${filtersParam ? '&' + filtersParam : ''}`;
        const response = await fetch(url);
        const data = await response.json();
        
        currentExample = data;
        selectedAnswer = null;
        
        // Отображаем пример
        expressionEl.textContent = `${data.expression} = ?`;
        
        // Создаём кнопки с вариантами
        renderOptions(data.options);
        
        // Сбрасываем состояние
        submitBtn.disabled = true;
        resultDisplay.style.display = 'none';
        exampleStartTime = Date.now();

        // Перезапускаем таймер
        if (typeof resetTimer === 'function') resetTimer();
        
    } catch (error) {
        console.error('Ошибка загрузки примера:', error);
        expressionEl.textContent = 'Ошибка загрузки';
    }
}

// Отрисовка вариантов ответа
function renderOptions(options) {
    optionsSection.innerHTML = '';
    
    options.forEach(option => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = option;
        btn.dataset.value = option;
        
        btn.addEventListener('click', () => selectOption(option, btn));
        
        optionsSection.appendChild(btn);
    });
}

// Выбор варианта
function selectOption(value, btnElement) {
    // Снимаем выделение со всех кнопок
    document.querySelectorAll('.option-btn').forEach(btn => {
        btn.classList.remove('selected');
    });
    
    // Выделяем выбранную
    btnElement.classList.add('selected');
    selectedAnswer = value;
    
    // Разблокируем кнопку ответа
    submitBtn.disabled = false;
}

// Отправка ответа
async function submitAnswer() {
    if (selectedAnswer === null || !currentExample) return;
    
    const isCorrect = selectedAnswer === currentExample.correct_answer;
    
    // Обновляем UI
    showResult(isCorrect);
    highlightCorrectAnswer();
    
    // Обновляем счётчики
    totalCount++;
    if (isCorrect) {
        correctCount++;
        streak++;
        playCorrectSound();
    } else {
        streak = 0;
        playWrongSound();
    }

    updateStatsDisplay();

    // Проверяем поощрение
    if (isCorrect) {
        const matched = rewardSettings
            .filter(r => streak >= r.streak_threshold)
            .sort((a, b) => b.streak_threshold - a.streak_threshold)[0];
        if (matched) {
            showRewardAnimation(matched.animation, matched.streak_threshold);
            playRewardSound(matched.streak_threshold);
        }
    }

    // Отправляем на сервер
    try {
        const timerEnabled = document.getElementById('timer-enabled').checked;
        const timerLimit = parseInt(document.getElementById('timer-slider').value);

        await fetch('/api/answer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                example_id: currentExample.example_id,
                selected_answer: selectedAnswer,
                time_spent_ms: exampleStartTime ? Date.now() - exampleStartTime : 0,
                timer_enabled: timerEnabled,
                timer_limit_sec: timerEnabled ? timerLimit : null
            })
        });
    } catch (error) {
        console.error('Ошибка отправки ответа:', error);
    }
    
    // Через 2 секунды загружаем новый пример
    setTimeout(() => {
        loadNewExample();
    }, 2000);
}

// Показ результата
function showResult(isCorrect) {
    resultDisplay.style.display = 'block';
    resultIcon.textContent = isCorrect ? '✅' : '❌';
}

// Подсветка правильного ответа
function highlightCorrectAnswer() {
    const buttons = document.querySelectorAll('.option-btn');
    
    buttons.forEach(btn => {
        const value = parseInt(btn.dataset.value);
        if (value === currentExample.correct_answer) {
            btn.classList.add('correct');
        } else if (btn.classList.contains('selected')) {
            btn.classList.add('incorrect');
        }
    });
    
    submitBtn.disabled = true;
}

// Обновление отображения статистики
function updateStatsDisplay() {
    streakEl.textContent = streak;
    correctCountEl.textContent = correctCount;
    totalCountEl.textContent = totalCount;
}

// Показ анимации поощрения
function showRewardAnimation(animationType, level) {
    const overlay = document.createElement('div');
    overlay.className = `reward-overlay reward-${animationType}`;

    const emojis = {
        confetti: ['🎉', '✨', '⭐'],
        fireworks: ['🎆', '🎇', '💥'],
        star_explosion: ['⭐', '🌟', '💫'],
        balloons: ['🎈', '🎊', '🥳'],
        stars: ['⭐', '✨', '🌟']
    };
    const set = emojis[animationType] || ['🎉'];
    const count = level >= 10 ? 20 : level >= 5 ? 14 : 8;

    for (let i = 0; i < count; i++) {
        const particle = document.createElement('span');
        particle.className = 'reward-particle';
        particle.textContent = set[i % set.length];
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 0.5 + 's';
        particle.style.fontSize = (24 + Math.random() * 24) + 'px';
        overlay.appendChild(particle);
    }

    const label = document.createElement('div');
    label.className = 'reward-label';
    label.textContent = level >= 10 ? `🌟 Серия ${level}! Невероятно!` :
                        level >= 5  ? `🎆 Серия ${level}! Отлично!` :
                                      `🎉 Серия ${level}!`;
    overlay.appendChild(label);
    document.body.appendChild(overlay);

    setTimeout(() => overlay.remove(), 2200);
}

// Запуск
init();