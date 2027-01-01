// --- Cookie helpers for Theme Switcher ---
function setCookie(name, value, days) {
    const date = new Date();
    date.setTime(date.getTime() + days * 24 * 60 * 60 * 1000);
    document.cookie = `${name}=${value}; expires=${date.toUTCString()}; path=/`;
}

function getCookie(name) {
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
        const [key, val] = cookie.trim().split('=');
        if (key === name) return val;
    }
    return null;
}

function applyTheme(theme) {
    const btn = document.getElementById('theme-toggle');
    if (theme === 'dark') {
        document.body.classList.add('dark-mode');
        if (btn) btn.innerHTML = "<i class='bx bx-sun'></i> Light Mode";
    } else {
        document.body.classList.remove('dark-mode');
        if (btn) btn.innerHTML = "<i class='bx bx-moon'></i> Dark Mode";
    }
}

document.addEventListener('DOMContentLoaded', function () {
    const savedTheme = getCookie('theme') || 'light';
    applyTheme(savedTheme);

    const toggleBtn = document.getElementById('theme-toggle');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', function () {
            const nextTheme = document.body.classList.contains('dark-mode') ? 'light' : 'dark';
            setCookie('theme', nextTheme, 30);
            applyTheme(nextTheme);
        });
    }

    const sidebar = document.querySelector('.sidebar');
    const menuBtn = document.querySelector('.menu-btn');
    if (sidebar && menuBtn) {
        if (window.innerWidth <= 768) {
            sidebar.classList.remove('active');
        }
        menuBtn.addEventListener('click', () => {
            sidebar.classList.toggle('active');
        });
    }

    const features = document.querySelectorAll('.col-md-4');
    if (features.length > 0) {
        function checkFeatures() {
            features.forEach(feature => {
                const featurePosition = feature.getBoundingClientRect().top;
                const screenPosition = window.innerHeight / 1.2;
                if (featurePosition < screenPosition) {
                    feature.style.opacity = '1';
                    feature.style.transform = 'translateY(0)';
                }
            });
        }

        features.forEach(feature => {
            feature.style.transition = 'all 0.5s ease';
            feature.style.opacity = '0';
            feature.style.transform = 'translateY(20px)';
        });

        window.addEventListener('scroll', checkFeatures);
        checkFeatures();
    }
});