// Панель родителя

// DOM элементы
const rewardLevelsContainer = document.getElementById('reward-levels');
const soundEnabledCheckbox = document.getElementById('sound-enabled');
const saveSettingsBtn = document.getElementById('save-settings');
const dateFromInput = document.getElementById('date-from');
const dateToInput = document.getElementById('date-to');
const applyFilterBtn = document.getElementById('apply-filter');

// Инициализация
async function init() {
    await loadSettings();
    await loadStats();
    setupEventListeners();
}

// Настройка обработчиков
function setupEventListeners() {
    saveSettingsBtn.addEventListener('click', saveSettings);
    applyFilterBtn.addEventListener('click', loadStats);
    
    // Устанавливаем даты по умолчанию (последние 7 дней)
    const today = new Date();
    const weekAgo = new Date(today - 7 * 24 * 60 * 60 * 1000);
    
    dateToInput.value = today.toISOString().split('T')[0];
    dateFromInput.value = weekAgo.toISOString().split('T')[0];
}

// Загрузка настроек
async function loadSettings() {
    try {
        const response = await fetch('/api/settings/rewards');
        const settings = await response.json();
        
        renderRewardLevels(settings.levels);
        soundEnabledCheckbox.checked = settings.sound_enabled;
    } catch (error) {
        console.error('Ошибка загрузки настроек:', error);
        // Устанавливаем настройки по умолчанию
        renderRewardLevels([
            { streak_threshold: 2, animation: 'confetti' },
            { streak_threshold: 5, animation: 'fireworks' },
            { streak_threshold: 10, animation: 'star_explosion' }
        ]);
    }
}

// Отрисовка уровней поощрений
function renderRewardLevels(levels) {
    rewardLevelsContainer.innerHTML = '';
    
    const animations = ['confetti', 'fireworks', 'star_explosion', 'balloons', 'stars'];
    
    levels.forEach((level, index) => {
        const div = document.createElement('div');
        div.className = 'reward-level';
        
        div.innerHTML = `
            <span>Уровень ${index + 1}:</span>
            <input type="number" class="threshold-input" value="${level.streak_threshold}" min="1" max="100">
            <span>правильных подряд</span>
            <select class="animation-select">
                ${animations.map(anim => `
                    <option value="${anim}" ${anim === level.animation ? 'selected' : ''}>
                        ${getAnimationName(anim)}
                    </option>
                `).join('')}
            </select>
        `;
        
        rewardLevelsContainer.appendChild(div);
    });
}

// Получение названия анимации
function getAnimationName(anim) {
    const names = {
        'confetti': 'Конфетти',
        'fireworks': 'Фейерверк',
        'star_explosion': 'Взрыв звёзд',
        'balloons': 'Шарики',
        'stars': 'Звёзды'
    };
    return names[anim] || anim;
}

// Сохранение настроек
async function saveSettings() {
    const levels = [];
    const levelDivs = rewardLevelsContainer.querySelectorAll('.reward-level');
    
    levelDivs.forEach(div => {
        const threshold = parseInt(div.querySelector('.threshold-input').value);
        const animation = div.querySelector('.animation-select').value;
        levels.push({ streak_threshold: threshold, animation });
    });
    
    try {
        const response = await fetch('/api/settings/rewards', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                levels,
                sound_enabled: soundEnabledCheckbox.checked
            })
        });
        
        if (response.ok) {
            alert('Настройки сохранены!');
        } else {
            alert('Ошибка сохранения настроек');
        }
    } catch (error) {
        console.error('Ошибка сохранения настроек:', error);
        alert('Ошибка сохранения настроек');
    }
}

// Загрузка статистики
async function loadStats() {
    try {
        const dateFrom = dateFromInput.value;
        const dateTo = dateToInput.value;
        
        let url = '/api/stats';
        if (dateFrom && dateTo) {
            url += `?date_from=${dateFrom}&date_to=${dateTo}`;
        }
        
        const response = await fetch(url);
        const stats = await response.json();
        
        renderStats(stats);
    } catch (error) {
        console.error('Ошибка загрузки статистики:', error);
    }
}

// Отрисовка статистики
function renderStats(stats) {
    // Основные показатели
    document.getElementById('total-examples').textContent = stats.total_examples;
    document.getElementById('correct-count').textContent = stats.correct_count;
    document.getElementById('correct-percent').textContent = stats.correct_percent + '%';
    document.getElementById('incorrect-count').textContent = stats.incorrect_count;
    document.getElementById('incorrect-percent').textContent = stats.incorrect_percent + '%';
    document.getElementById('best-streak').textContent = stats.best_streak;
    
    // Время ответа (мс → секунды)
    document.getElementById('avg-time-correct').textContent = (stats.avg_time_correct_ms / 1000).toFixed(1);
    document.getElementById('avg-time-incorrect').textContent = (stats.avg_time_incorrect_ms / 1000).toFixed(1);
    
    // Распределение по числам
    renderDistribution(stats.factor_distribution);
}

// Отрисовка распределения по числам
function renderDistribution(distribution) {
    const tbody = document.getElementById('distribution-body');
    tbody.innerHTML = '';
    
    for (let i = 3; i <= 9; i++) {
        const data = distribution[i.toString()] || { correct: 0, incorrect: 0 };
        const total = data.correct + data.incorrect;
        
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><strong>${i}</strong></td>
            <td style="color: #4CAF50;">${data.correct}</td>
            <td style="color: #F44336;">${data.incorrect}</td>
            <td>${total}</td>
        `;
        tbody.appendChild(row);
    }
}

// Запуск
init();