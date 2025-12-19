/**
 * TruthLens - Fake News Detector
 * Premium Interactive JavaScript
 */

// ========================================
// DOM Elements
// ========================================

const textInput = document.getElementById('text-input');
const urlInput = document.getElementById('url-input');
const analyzeBtn = document.getElementById('analyze-btn');
const resetBtn = document.getElementById('reset-btn');
const errorMessage = document.getElementById('error-message');
const resultsSection = document.getElementById('results-section');

// Tab Elements
const tabBtns = document.querySelectorAll('.tab-btn');
const textPanel = document.getElementById('text-panel');
const urlPanel = document.getElementById('url-panel');

// Result Elements
const verdictCard = document.getElementById('verdict-card');
const verdictIcon = document.getElementById('verdict-icon');
const verdictLabel = document.getElementById('verdict-label');
const verdictBadge = document.getElementById('verdict-badge');
const verdictConfidence = document.getElementById('verdict-confidence');
const meterFill = document.getElementById('meter-fill');
const meterValue = document.getElementById('meter-value');

// Score Elements
const mlScore = document.getElementById('ml-score');
const sourceScore = document.getElementById('source-score');
const webScore = document.getElementById('web-score');
const factScore = document.getElementById('fact-score');
const freshScore = document.getElementById('fresh-score');

// Explanation Elements
const explanationSummary = document.getElementById('explanation-summary');
const signalsContainer = document.getElementById('signals-container');
const recommendationsContainer = document.getElementById('recommendations-container');
const recommendationsList = document.getElementById('recommendations-list');

// Additional Sections
const phrasesSection = document.getElementById('phrases-section');
const phrasesList = document.getElementById('phrases-list');
const factchecksSection = document.getElementById('factchecks-section');
const factchecksList = document.getElementById('factchecks-list');
const sourceSection = document.getElementById('source-section');
const sourceInfo = document.getElementById('source-info');

// Current active tab
let activeTab = 'text';

// Web verification toggle
const webVerifyToggle = document.getElementById('web-verify-toggle');

// Feedback elements
const feedbackSection = document.getElementById('feedback-section');
const feedbackButtons = document.querySelectorAll('.feedback-btn');
const feedbackThanks = document.getElementById('feedback-thanks');

// Store current analysis result for feedback
let currentAnalysisResult = null;
let currentAnalyzedText = null;

// ========================================
// Initialization
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    initParticles();
    initTypingEffect();
    initStatsCounter();
    console.log('🔍 TruthLens initialized');
});

// ========================================
// Particle Background
// ========================================

function initParticles() {
    const container = document.getElementById('particles');
    if (!container) return;

    const particleCount = 50;

    for (let i = 0; i < particleCount; i++) {
        createParticle(container);
    }
}

function createParticle(container) {
    const particle = document.createElement('div');
    particle.style.cssText = `
        position: absolute;
        width: ${Math.random() * 4 + 1}px;
        height: ${Math.random() * 4 + 1}px;
        background: rgba(0, 212, 255, ${Math.random() * 0.5 + 0.2});
        border-radius: 50%;
        left: ${Math.random() * 100}%;
        top: ${Math.random() * 100}%;
        animation: particleFloat ${Math.random() * 10 + 10}s linear infinite;
        animation-delay: ${Math.random() * -20}s;
    `;
    container.appendChild(particle);
}

// Add particle animation keyframes
const particleStyle = document.createElement('style');
particleStyle.textContent = `
    @keyframes particleFloat {
        0%, 100% {
            transform: translateY(0) translateX(0);
            opacity: 0;
        }
        10% {
            opacity: 1;
        }
        90% {
            opacity: 1;
        }
        100% {
            transform: translateY(-100vh) translateX(${Math.random() * 100 - 50}px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(particleStyle);

// ========================================
// Typing Effect
// ========================================

function initTypingEffect() {
    const taglineEl = document.getElementById('tagline');
    if (!taglineEl) return;

    const phrases = [
        'Verify news credibility with AI',
        'Detect misinformation instantly',
        '6 detection layers for accuracy',
        'Know the truth before you share'
    ];

    let phraseIndex = 0;
    let charIndex = 0;
    let isDeleting = false;
    let typingSpeed = 80;

    function type() {
        const currentPhrase = phrases[phraseIndex];

        if (isDeleting) {
            taglineEl.textContent = currentPhrase.substring(0, charIndex - 1);
            charIndex--;
            typingSpeed = 40;
        } else {
            taglineEl.textContent = currentPhrase.substring(0, charIndex + 1);
            charIndex++;
            typingSpeed = 80;
        }

        if (!isDeleting && charIndex === currentPhrase.length) {
            isDeleting = true;
            typingSpeed = 2000; // Pause at end
        } else if (isDeleting && charIndex === 0) {
            isDeleting = false;
            phraseIndex = (phraseIndex + 1) % phrases.length;
            typingSpeed = 500; // Pause before new phrase
        }

        setTimeout(type, typingSpeed);
    }

    type();
}

// ========================================
// Stats Counter Animation
// ========================================

function initStatsCounter() {
    const statNumbers = document.querySelectorAll('.stat-number');

    statNumbers.forEach(stat => {
        const target = parseInt(stat.dataset.count);
        animateCounter(stat, target);
    });
}

function animateCounter(element, target) {
    let current = 0;
    const duration = 2000;
    const steps = 60;
    const increment = target / steps;
    const stepTime = duration / steps;

    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            current = target;
            clearInterval(timer);
        }

        // Format based on size
        if (target >= 1000) {
            element.textContent = Math.floor(current).toLocaleString();
        } else {
            element.textContent = Math.floor(current);
        }
    }, stepTime);
}

// ========================================
// Tab Switching
// ========================================

tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        activeTab = tab;

        tabBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        if (tab === 'text') {
            textPanel.classList.add('active');
            urlPanel.classList.remove('active');
        } else {
            urlPanel.classList.add('active');
            textPanel.classList.remove('active');
        }
    });
});

// ========================================
// Analyze Button
// ========================================

analyzeBtn.addEventListener('click', async () => {
    let payload = {};

    if (activeTab === 'text') {
        const text = textInput.value.trim();
        if (!text) {
            showError('Please enter some text to analyze.');
            return;
        }
        payload.text = text;
        currentAnalyzedText = text;
    } else {
        let url = urlInput.value.trim();
        if (!url) {
            showError('Please enter a URL to analyze.');
            return;
        }
        // Add protocol if missing
        if (!url.startsWith('http://') && !url.startsWith('https://')) {
            url = 'https://' + url;
        }
        payload.url = url;
        currentAnalyzedText = url;
    }

    // Add web verification toggle state
    payload.use_web_verification = webVerifyToggle ? webVerifyToggle.checked : false;

    hideError();
    resultsSection.classList.add('hidden');
    setLoading(true);

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok || data.status === 'error') {
            showError(data.error || 'An error occurred during analysis.');
            return;
        }

        displayResults(data);

    } catch (error) {
        console.error('Analysis error:', error);
        showError('Failed to connect to the server. Please try again.');
    } finally {
        setLoading(false);
    }
});

// ========================================
// Reset Button
// ========================================

resetBtn.addEventListener('click', () => {
    textInput.value = '';
    urlInput.value = '';
    resultsSection.classList.add('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// ========================================
// Display Results
// ========================================

function displayResults(data) {
    resultsSection.classList.remove('hidden');

    const mlOnlyMode = data.ml_only_mode || false;

    // Store result for feedback
    currentAnalysisResult = data;

    // Animate in with delay
    setTimeout(() => {
        updateVerdictCard(data);
        updateSubScores(data.sub_scores, mlOnlyMode);
        updateExplanation(data.explanation, mlOnlyMode);
        updatePhrases(data.suspicious_phrases);

        // Only show fact-checks and web articles if not in ML-only mode
        if (mlOnlyMode) {
            factchecksSection.classList.add('hidden');
        } else {
            updateFactChecks(data.fact_checks);
        }

        updateSourceInfo(data.source_info);

        // Reset feedback section
        resetFeedbackSection();
    }, 100);

    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function updateVerdictCard(data) {
    const verdict = data.verdict;
    const confidence = data.confidence;
    const credibilityScore = data.credibility_score;

    verdictCard.classList.remove('real', 'fake', 'uncertain');

    if (verdict === 'REAL') {
        verdictCard.classList.add('real');
        verdictIcon.textContent = '✅';
        verdictLabel.textContent = 'Likely Genuine';
        verdictBadge.textContent = 'VERIFIED';
        verdictBadge.style.background = 'var(--color-success-bg)';
        verdictBadge.style.color = 'var(--color-success)';
    } else if (verdict === 'FAKE') {
        verdictCard.classList.add('fake');
        verdictIcon.textContent = '⚠️';
        verdictLabel.textContent = 'Likely Fake';
        verdictBadge.textContent = 'WARNING';
        verdictBadge.style.background = 'var(--color-danger-bg)';
        verdictBadge.style.color = 'var(--color-danger)';
    } else {
        verdictCard.classList.add('uncertain');
        verdictIcon.textContent = '❓';
        verdictLabel.textContent = 'Uncertain';
        verdictBadge.textContent = 'REVIEW';
        verdictBadge.style.background = 'var(--color-warning-bg)';
        verdictBadge.style.color = 'var(--color-warning)';
    }

    verdictConfidence.textContent = `Confidence: ${Math.round(confidence * 100)}%`;

    // Animate meter
    setTimeout(() => {
        meterFill.style.width = `${credibilityScore}%`;
        animateCounter(meterValue, credibilityScore);
        meterValue.textContent = credibilityScore + '%';
    }, 300);
}

function updateSubScores(scores, mlOnlyMode = false) {
    if (!scores) return;

    const scoreMap = {
        'ml_score': mlScore,
        'source_credibility': sourceScore,
        'web_corroboration': webScore,
        'fact_check_score': factScore,
        'freshness_score': freshScore
    };

    // Scores to hide in ML-only mode
    const webScoreKeys = ['web_corroboration', 'fact_check_score', 'freshness_score', 'source_credibility'];

    Object.entries(scoreMap).forEach(([key, element], index) => {
        if (!element) return;

        // Hide web-related scores in ML-only mode
        if (mlOnlyMode && webScoreKeys.includes(key)) {
            element.style.display = 'none';
            return;
        } else {
            element.style.display = '';
        }

        const score = scores[key] || 0;
        const percentage = Math.round(score * 100);
        const valueEl = element.querySelector('.score-value');
        const barFill = element.querySelector('.score-bar-fill');

        // Animate with delay
        setTimeout(() => {
            valueEl.textContent = `${percentage}%`;
            barFill.style.width = `${percentage}%`;

            element.classList.remove('positive', 'negative', 'neutral');
            if (score >= 0.6) {
                element.classList.add('positive');
            } else if (score <= 0.4) {
                element.classList.add('negative');
            } else {
                element.classList.add('neutral');
            }
        }, index * 100);
    });
}

function updateExplanation(explanation, mlOnlyMode = false) {
    if (!explanation) return;

    explanationSummary.textContent = explanation.summary || '';

    signalsContainer.innerHTML = '';
    if (explanation.signals && explanation.signals.length > 0) {
        // Signals to hide in ML-only mode
        const webSignalNames = ['Web Corroboration', 'Fact Checks', 'Source Credibility', 'Freshness'];

        let filteredSignals = explanation.signals;
        if (mlOnlyMode) {
            filteredSignals = explanation.signals.filter(
                signal => !webSignalNames.includes(signal.name)
            );
        }

        filteredSignals.forEach((signal, index) => {
            const signalEl = document.createElement('div');
            signalEl.className = `signal-item ${signal.impact}`;
            signalEl.style.animationDelay = `${index * 0.1}s`;
            signalEl.innerHTML = `
                <span class="signal-icon">${signal.icon || '•'}</span>
                <div class="signal-info">
                    <div class="signal-name">${signal.name}</div>
                    <div class="signal-desc">${signal.description}</div>
                </div>
                <span class="signal-badge ${signal.impact}">${signal.impact}</span>
            `;
            signalsContainer.appendChild(signalEl);
        });
    }

    if (explanation.recommendations && explanation.recommendations.length > 0) {
        recommendationsContainer.classList.remove('hidden');
        recommendationsList.innerHTML = '';
        explanation.recommendations.forEach(rec => {
            const li = document.createElement('li');
            li.textContent = rec;
            recommendationsList.appendChild(li);
        });
    } else {
        recommendationsContainer.classList.add('hidden');
    }
}

function updatePhrases(phrases) {
    if (!phrases || phrases.length === 0) {
        phrasesSection.classList.add('hidden');
        return;
    }

    phrasesSection.classList.remove('hidden');
    phrasesList.innerHTML = '';

    const uniquePhrases = [...new Set(phrases.map(p => p.phrase || p))];

    uniquePhrases.forEach((phrase, index) => {
        const tag = document.createElement('span');
        tag.className = 'phrase-tag';
        tag.textContent = phrase;
        tag.style.animationDelay = `${index * 0.05}s`;
        phrasesList.appendChild(tag);
    });
}

function updateFactChecks(factChecks) {
    if (!factChecks || factChecks.length === 0) {
        factchecksSection.classList.add('hidden');
        return;
    }

    factchecksSection.classList.remove('hidden');
    factchecksList.innerHTML = '';

    factChecks.forEach(check => {
        const item = document.createElement('div');
        item.className = 'factcheck-item';

        let ratingClass = 'mixed';
        const rating = check.rating_normalized || 0.5;
        if (rating >= 0.7) ratingClass = 'true';
        else if (rating <= 0.3) ratingClass = 'false';

        item.innerHTML = `
            <div class="factcheck-claim">${check.claim_text || check.title || 'Claim'}</div>
            <span class="factcheck-rating ${ratingClass}">${check.rating || 'Unknown'}</span>
            <div class="factcheck-source">Source: ${check.publisher || 'Unknown'}</div>
        `;
        factchecksList.appendChild(item);
    });
}

function updateSourceInfo(info) {
    if (!info || (!info.domain && !info.author && !info.publish_date)) {
        sourceSection.classList.add('hidden');
        return;
    }

    sourceSection.classList.remove('hidden');

    let html = '<div class="source-info-grid">';

    if (info.domain) {
        html += `
            <div class="source-info-item">
                <div class="source-info-label">Domain</div>
                <div class="source-info-value">${info.domain}</div>
            </div>
        `;
    }

    if (info.author) {
        html += `
            <div class="source-info-item">
                <div class="source-info-label">Author</div>
                <div class="source-info-value">${info.author}</div>
            </div>
        `;
    }

    if (info.publish_date) {
        const date = new Date(info.publish_date);
        const formatted = date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
        html += `
            <div class="source-info-item">
                <div class="source-info-label">Published</div>
                <div class="source-info-value">${formatted}</div>
            </div>
        `;
    }

    if (info.title) {
        html += `
            <div class="source-info-item" style="grid-column: 1 / -1">
                <div class="source-info-label">Title</div>
                <div class="source-info-value">${info.title}</div>
            </div>
        `;
    }

    html += '</div>';
    sourceInfo.innerHTML = html;
}

// ========================================
// Utility Functions
// ========================================

function setLoading(isLoading) {
    const btnText = analyzeBtn.querySelector('.btn-text');
    const btnLoader = analyzeBtn.querySelector('.btn-loader');

    if (isLoading) {
        analyzeBtn.disabled = true;
        btnText.classList.add('hidden');
        btnLoader.classList.remove('hidden');
    } else {
        analyzeBtn.disabled = false;
        btnText.classList.remove('hidden');
        btnLoader.classList.add('hidden');
    }
}

function showError(message) {
    const errorText = errorMessage.querySelector('.error-text');
    errorText.textContent = message;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

// ========================================
// Keyboard Shortcuts
// ========================================

document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        analyzeBtn.click();
    }
});

// ========================================
// Button Particles Effect
// ========================================

analyzeBtn.addEventListener('mouseenter', () => {
    const particlesContainer = document.getElementById('btn-particles');
    if (!particlesContainer) return;

    for (let i = 0; i < 5; i++) {
        const particle = document.createElement('span');
        particle.style.cssText = `
            position: absolute;
            width: 4px;
            height: 4px;
            background: white;
            border-radius: 50%;
            left: ${Math.random() * 100}%;
            top: ${Math.random() * 100}%;
            animation: btnParticle 0.6s ease-out forwards;
        `;
        particlesContainer.appendChild(particle);

        setTimeout(() => particle.remove(), 600);
    }
});

// Add button particle animation
const btnParticleStyle = document.createElement('style');
btnParticleStyle.textContent = `
    @keyframes btnParticle {
        0% {
            transform: scale(0);
            opacity: 1;
        }
        100% {
            transform: scale(3) translateY(-20px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(btnParticleStyle);

// ========================================
// Feedback System
// ========================================

function resetFeedbackSection() {
    // Show feedback buttons, hide thank you message
    if (feedbackThanks) feedbackThanks.classList.add('hidden');

    feedbackButtons.forEach(btn => {
        btn.disabled = false;
        btn.classList.remove('selected');
    });
}

async function submitFeedback(feedbackType) {
    if (!currentAnalysisResult || !currentAnalyzedText) {
        console.error('No analysis result to provide feedback for');
        return;
    }

    // Disable all buttons and mark selected
    feedbackButtons.forEach(btn => {
        btn.disabled = true;
        if (btn.dataset.feedback === feedbackType) {
            btn.classList.add('selected');
        }
    });

    try {
        const response = await fetch('/api/feedback', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: currentAnalyzedText,
                model_verdict: currentAnalysisResult.verdict,
                model_confidence: currentAnalysisResult.confidence,
                credibility_score: currentAnalysisResult.credibility_score,
                user_feedback: feedbackType
            })
        });

        const data = await response.json();

        if (data.success) {
            // Show thank you message
            if (feedbackThanks) feedbackThanks.classList.remove('hidden');
        } else {
            console.error('Feedback failed:', data.error);
            // Re-enable buttons on error
            feedbackButtons.forEach(btn => {
                btn.disabled = false;
                btn.classList.remove('selected');
            });
        }
    } catch (error) {
        console.error('Feedback error:', error);
        feedbackButtons.forEach(btn => {
            btn.disabled = false;
            btn.classList.remove('selected');
        });
    }
}

// Add click handlers to feedback buttons
feedbackButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        const feedbackType = btn.dataset.feedback;
        submitFeedback(feedbackType);
    });
});
