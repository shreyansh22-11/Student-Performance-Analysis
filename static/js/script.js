// Auto-hide messages after 5 seconds
function autoHideMessage() {
    const messages = document.querySelectorAll('.message');
    messages.forEach(msg => {
        if(msg.classList.contains('success')) {
            setTimeout(() => {
                msg.style.display = 'none';
            }, 5000);
        }
    });
}

// Run on page load
document.addEventListener('DOMContentLoaded', autoHideMessage);

// Add smooth scroll behavior
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if(target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});

// Format numbers with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}
