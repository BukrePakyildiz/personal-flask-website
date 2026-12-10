from flask import Flask, render_template, abort

app = Flask(__name__)

# KİTAP VE BLOG YAZILARI LİSTESİ
BLOG_POSTS = [
        {
        "id": 5,
        "title": "Kalk Bi Dopamin Demle",
        "category": "Book Review",
        "date": "November 02, 2026",
        "image": "memory.jpeg",
        "summary": "by Serkan Karaismailoğlu, and  M. Ali Karaismailoğlu",
        "content": """..

..."""
    },
    {
        "id": 4,
        "title": "Siddhartha",
        "category": "Book Review",
        "date": "September 28, 2026",
        "image": "fades.jpeg",
        "summary": "by Hermann Hesse",
        "content": """Hermann Hesse's Siddhartha is a timeless journey into the depths of human consciousness and spiritual awakening. The narrative follows a young seeker who leaves everything behind to discover the true meaning of existence. Through encounters with ascetics, courtesans, and ordinary people, he learns that wisdom cannot be taught. Instead, true understanding can only be achieved through direct personal experience and inner reflection.

The beauty of the novel lies in its gentle reminder that life's answers are found within ourselves rather than external dogmas. Hesse paints a vivid picture of a soul striving for harmony in a chaotic and unpredictable world. Reading this masterpiece felt like taking a quiet pause from the modern rush of everyday life. It offers a peaceful sanctuary for anyone trying to navigate their own unique path of self-discovery."""
    },
    {
        "id": 3,
        "title": "The Factory",
        "category": "Book Review",
        "date": "September 15, 2026",
        "image": "factory.jpeg",
        "summary": "by Hiroko Oyamada",
        "content": """Hiroko Oyamada's The Factory presents a surreal and mesmerizing look into the monotonous routines of modern corporate life. The story revolves around three different characters whose lives become entirely consumed by a massive, labyrinthine industrial complex. Oyamada uses subtle magical realism to highlight the alienation and quiet absurdity of endless labor. Every page evokes a haunting atmosphere where human identity slowly dissolves into paperwork and automated tasks.

As someone who spends a lot of time analyzing systems, I found the book's critique of relentless productivity deeply fascinating. The author manages to turn ordinary office tedium into a captivating and slightly eerie literary experience. It makes you question the invisible boundaries of the spaces where we spend most of our working hours. Ultimately, it serves as a gentle caution against letting structured systems completely override our personal lives."""
    },
    {
        "id": 2,
        "title": "A Man Called Ove",
        "category": "Book Review",
        "date": "September 12, 2026",
        "image": "ove.jpeg",
        "summary": "by Fredrik Backman",
        "content": """Fredrik Backman's A Man Called Ove is a heartwarming exploration of grief, unexpected friendships, and community spirit. At first glance, Ove appears to be a grumpy old man obsessed with rigid rules and neighborhood order. However, beneath his stubborn exterior lies a deeply compassionate soul carrying a profound sense of loss. When a vibrant young family moves in next door, his carefully guarded solitude begins to unravel in the most delightful ways.

The novel brilliantly balances laugh-out-loud humor with touching moments that genuinely tug at your heartstrings. Backman reminds us that everyone carries a heavy invisible story that shapes the way they interact with the world. Reading about Ove's gradual transformation taught me a lot about patience and human connection. It is the kind of comforting book that stays with you long after you turn the final page."""
    },
    {
        "id": 1,
        "title": "Before Your Memory Fades",
        "category": "Book Review",
        "date": "September 01, 2026",
        "image": "memory.jpeg",
        "summary": "by Toshikazu Kawaguchi",
        "content": """Toshikazu Kawaguchi returns with another emotional chapter in his beloved magical cafe series centered around time travel. This installment brings new visitors to the mysterious establishment where customers can briefly return to the past. The catch, however, remains unchanged: they must return to the present before their cup of coffee completely cools down. Each story explores the unspoken regrets and tender reconciliations shared between ordinary people and their loved ones.

The narrative gently proves that changing the past is impossible, but changing our perspective on it is entirely within our reach. Kawaguchi writes with a minimalist yet profoundly touching style that resonates deeply with anyone who cherishes memories. Turning the pages felt like sipping a warm drink on a quiet, rainy afternoon of reflection. It is a gentle literary reminder to cherish our present moments before they turn into yesterday."""
    }
]

PROJECTS = [
{
    "title": "Customer Segmentation & RFM Analysis",
    "category": "Data Analytics / Python",
    "description": "A large-scale customer segmentation and RFM analysis project built with Python, Pandas, and K-Means clustering.",
    "link": "https://github.com/BukrePakyildiz"
},
{
    "title": "Personal Flask Website",
    "category": "Web Development / Python",
    "description": "A Flask-based personal website where I share my thoughts, projects, and book notes.",
    "link": "https://github.com/BukrePakyildiz"
},
{
    "title": "AdventureWorks SQL Project",
    "category": "Database / T-SQL",
    "description": "A hands-on T-SQL project using the AdventureWorks database to demonstrate data-quality checks, reporting queries, triggers, stored procedures, and transaction management.",
    "link": "https://github.com/BukrePakyildiz/AdventureWorks-SQL-Project"
},
{
    "title": "Cosmetic Content Research",
    "category": "Web Development / Python",
    "description": "A Flask-based survey platform for comparing consumer responses to AI-generated and human-written cosmetic product content.",
    "link": "https://github.com/BukrePakyildiz/cosmetic_content_research"
},
{
    "title": "Credit Application Dropout Prediction",
    "category": "Machine Learning / Python",
    "description": "A machine learning project that analyzes credit application dropouts and compares Logistic Regression with Gradient Boosting models.",
    "link": "https://github.com/BukrePakyildiz/credit-application-dropout-prediction"
},
{
    "title": "Time Series Analysis: ARIMA & ARMA",
    "category": "Data Analytics / Python",
    "description": "A Python-based time series analysis project that models and evaluates temporal patterns using AR(2) and ARMA(1,1) methods.",
    "link": "https://github.com/BukrePakyildiz/time-series-analysis-arima-arma"
}


]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/blog')
def blog():
    return render_template('blog.html', posts=BLOG_POSTS)

@app.route('/projects')
def projects():
    return render_template('projects.html', projects=PROJECTS)

# TIKLANDIĞINDA İÇERİĞİ GÖRÜNTÜLEYECEĞİMİZ DETAY ROTASI
@app.route('/blog/<int:post_id>')
def post_detail(post_id):
    post = next((p for p in BLOG_POSTS if p["id"] == post_id), None)
    if post is None:
        abort(404)
    return render_template('post_detail.html', post=post)

if __name__ == '__main__':
    app.run()
@app.route('/publications')
def publications():
    return render_template('index.html')

@app.route('/certifications')
def certifications():
    return render_template('certifications.html')

