document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyzeBtn');
    // Social Media Connection Simulation
    function connectPlatform(platform, btn) {
        if (btn.classList.contains('connected')) return;

        const originalText = btn.innerText;
        btn.innerText = 'Connecting...';
        btn.style.opacity = '0.7';
        btn.style.pointerEvents = 'none';

        // Simulate OAuth / Linking delay
        setTimeout(() => {
            btn.innerText = 'Connected ✓';
            btn.classList.add('connected');
            btn.style.opacity = '1';
            btn.style.pointerEvents = 'auto';

            // Notify user
            const toast = document.createElement('div');
            toast.className = 'glass-card';
            toast.style = `
            position: fixed; bottom: 30px; right: 30px; 
            padding: 15px 25px; z-index: 10000; 
            border-left: 4px solid #10b981;
            animation: slideInRight 0.5s ease-out;
        `;
            toast.innerHTML = `<span style="font-weight:700; color:#10b981;">SUCCESS:</span> ${platform} account linked to CyberGuard.`;
            document.body.appendChild(toast);

            setTimeout(() => {
                toast.style.animation = 'fadeOut 0.5s ease-in forwards';
                setTimeout(() => toast.remove(), 500);
            }, 3000);
        }, 2000);
    }

    // Attach to window for onclick access
    window.connectPlatform = connectPlatform;
    // Pricing Toggle Logic
    const pricingToggle = document.getElementById('pricingToggle');
    const proPrice = document.getElementById('proPrice');
    const enterprisePrice = document.getElementById('enterprisePrice');
    const monthlyLabel = document.getElementById('monthlyLabel');
    const yearlyLabel = document.getElementById('yearlyLabel');
    const proYearlyNote = document.getElementById('proYearlyNote');

    if (pricingToggle) {
        pricingToggle.addEventListener('change', function () {
            if (this.checked) {
                // Yearly
                proPrice.innerText = '$15.99';
                enterprisePrice.innerText = '$79';
                monthlyLabel.classList.remove('active');
                yearlyLabel.classList.add('active');
                proYearlyNote.classList.remove('hidden');
            } else {
                // Monthly
                proPrice.innerText = '$19.99';
                enterprisePrice.innerText = '$99';
                monthlyLabel.classList.add('active');
                yearlyLabel.classList.remove('active');
                proYearlyNote.classList.add('hidden');
            }
        });
    }
    const textInput = document.getElementById('textInput');
    const resultContainer = document.getElementById('resultContainer');
    const resultLabel = document.getElementById('resultLabel');
    const confidenceScore = document.getElementById('confidenceScore');
    const resultMessage = document.getElementById('resultMessage');
    const sentimentTag = document.getElementById('sentimentTag');
    const autoModerate = document.getElementById('autoModerate');
    const socialFeed = document.getElementById('socialFeed');
    const reportBtn = document.getElementById('reportBtn');

    let lastAnalysis = null;

    // Initialize Lucide icons
    if (window.lucide) lucide.createIcons();

    analyzeBtn.addEventListener('click', async () => {
        const text = textInput.value.trim();
        if (!text) {
            alert('Please enter some text to analyze.');
            return;
        }

        analyzeBtn.classList.add('loading');
        resultContainer.classList.add('hidden');

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text })
            });

            const data = await response.json();
            lastAnalysis = data;

            await new Promise(r => setTimeout(r, 600));

            displayResult(data);
            addToFeed(data);

        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred.');
        } finally {
            analyzeBtn.classList.remove('loading');
        }
    });

    function displayResult(data) {
        resultContainer.classList.remove('hidden');
        resultContainer.className = 'result-container'; // Reset

        sentimentTag.textContent = data.sentiment;
        sentimentTag.className = `sentiment-tag ${data.sentiment.toLowerCase()}`;

        // Add language info if not English
        const langInfo = data.language !== 'English' ? `<span style="font-size:0.8rem; color:var(--text-secondary); margin-left:10px;">Detected: ${data.language}</span>` : '';

        if (data.result === 'bullying') {
            resultContainer.classList.add('result-bullying');
            resultLabel.innerHTML = `<i data-lucide="shield-alert" style="width: 20px; vertical-align: middle;"></i> Bullying Detected ${langInfo}`;
            resultLabel.style.color = 'var(--danger-color)';
            resultMessage.textContent = 'This content contains language classified as cyberbullying.';
        } else {
            resultContainer.classList.add('result-safe');
            resultLabel.innerHTML = `<i data-lucide="shield-check" style="width: 20px; vertical-align: middle;"></i> Content Safe ${langInfo}`;
            resultLabel.style.color = 'var(--success-color)';
            resultMessage.textContent = 'This content appears to be safe and positive.';
        }

        confidenceScore.textContent = `${data.confidence}% Confidence`;
        if (window.lucide) lucide.createIcons();
    }

    function addToFeed(data) {
        const placeholder = socialFeed.querySelector('.feed-placeholder');
        if (placeholder) placeholder.remove();

        const item = document.createElement('div');
        item.className = 'feed-item';

        const isHighRisk = data.result === 'bullying' && data.confidence > 70;
        const shouldBlur = isHighRisk && autoModerate.checked;

        const userName = ['User_', 'Guard_', 'Net_'][Math.floor(Math.random() * 3)] + Math.floor(Math.random() * 999);

        item.innerHTML = `
            <div class="feed-avatar"></div>
            <div class="feed-content">
                <div class="feed-user">
                    <span>${userName}</span>
                    <span class="feed-time">Just now</span>
                </div>
                <div class="feed-text ${shouldBlur ? 'blurred' : ''}" onclick="this.classList.remove('blurred')">
                    ${data.text}
                </div>
                <div class="feed-footer">
                    ${data.result === 'bullying' ? `<span class="moderate-badge"><i data-lucide="shield-alert" style="width:14px"></i> Flagged by AI</span>` : ''}
                    <span class="sentiment-tag ${data.sentiment.toLowerCase()}" style="font-size:10px; padding:2px 6px;">${data.sentiment}</span>
                </div>
            </div>
        `;

        socialFeed.prepend(item);
        if (window.lucide) lucide.createIcons();
    }

    reportBtn.addEventListener('click', async () => {
        if (!lastAnalysis) return;

        reportBtn.innerHTML = '<i data-lucide="check" style="width:14px"></i> Reported Successfully';
        reportBtn.style.color = 'var(--success-color)';

        try {
            await fetch('/report', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(lastAnalysis)
            });
        } catch (e) {
            console.error('Report failed', e);
        }

        setTimeout(() => {
            if (reportBtn) {
                reportBtn.innerHTML = '<i data-lucide="flag" style="width:14px"></i> Report Incorrect Detection';
                reportBtn.style.color = 'var(--text-secondary)';
            }
        }, 3000);
    });
});
