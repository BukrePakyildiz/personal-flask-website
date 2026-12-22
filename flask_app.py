import sys
from flask import Flask, render_template, abort, request, jsonify

app = Flask(__name__)

# KİTAP VE BLOG YAZILARI LİSTESİ
BLOG_POSTS = [
    {
        "id": 6,
        "title": "Anne of Green Gables",
        "category": "Book Review",
        "date": "December 12, 2026",
        "image": "anne-with-an-e.jpeg",
        "summary": "by L. M. Montgomery",
        "content": """ When you read a book matters a great deal, because your mood and the stage of life you are in can deepen it or make it shallower. I think I read Anne of Green Gables both too late and right on time. Too late, because I didn't find it especially layered in a literary sense, and its magic might have been easier to fall for at a younger age. Right on time, because two months before my 25th birthday, it reminded me that imagination isn't only for children.

First published in 1908, the novel follows Anne Shirley, an eleven-year-old orphan sent by mistake to an ageing brother and sister who had asked for a boy to help on their farm. Anne is a lot: talkative, dramatic and extremely extroverted. Yet the more I read, the more I saw how normal she is, and how close to the picture of a happy, healthy child. She is always looking for "scope for imagination", and it is what carries her through every hardship.

This connects to the previous book I reviewed here, Kalk Bi Dopamin Demle by Serkan Karaismailoğlu and M. Ali Karaismailoğlu. That review touched on how endless scrolling drains our dopamine, and Anne made me think that imagination pays the price too. Our days are so full of distractions that we rarely leave our minds an empty space in which to imagine.

I hope the dreams inside every child keep shining, and that they don't end with childhood but stay with the child within us."""
    },
    {
        "id": 5,
        "title": "Kalk Bi Dopamin Demle",
        "category": "Book Review",
        "date": "November 02, 2026",
        "image": "dopamine.jpeg",
        "summary": "by Serkan Karaismailoğlu, and  M. Ali Karaismailoğlu",
        "content": """This book came to me after a long, deep conversation with my cousin. She handed it over with one sentence: “I think you need to understand dopamine.” She was right. The book is packed with surprising facts, so instead of summarizing it, I'll just share the parts that stuck with me the most.

Before reading it, I thought of dopamine as simply the thing that keeps us going. It turns out it does much more than motivate us. Dopamine is what makes us curious, makes us search, and helps us think outside the box. It’s the strength we pull from when we need to fight back. From birth to death, it shapes how we experience life.

But according to the book, it has limits. It describes dopamine almost like a storage: if you spend it all on endless scrolling, it’s simply gone. This connects to homeostasis, the body’s need for balance. If you keep draining your dopamine, your body will eventually pull you back down to restore that balance, even if that means feeling sad or overwhelmed. And since we never let our dopamine rest anymore, the moment our phone dies, the heaviest thoughts rush back in.

The book offers a few rules, and the one that hit me hardest was: don't combine two dopamine sources at the same time. Tbh, this is my favorite thing to do. My idea of a perfect evening? Watching my favorite movie for the thousandth time with my favorite dessert (The Lion King + tiramisu, in case you wondered), while doing my 5-step skincare routine with my Medicube Booster Pro. But stacking pleasures like this teaches our brain that one good thing is never enough. The book even says you shouldn’t celebrate a success with a dinner with loved ones: the success itself should feel rewarding. Otherwise, over time, neither the success nor the dinner will feel like enough.

After finishing the book, I listened to the podcast "Küçük Alışkanlıkların Gücü" by Ortamlarda Satılacak Bilgi, and the two clicked together in my mind: the first step doesn’t have to be perfect. It just has to be a step, even a atomic one."""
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
        "image": "the-factory.jpeg",
        "summary": "by Hiroko Oyamada",
        "content": """I found this one while wandering between shelves in a bookstore. What caught my eye on the back cover was the idea of one workplace told through three different lives. As a new graduate about to step into the working world, I thought watching work life through three characters' eyes would be fun and, more importantly, a little educational. The word "Kafkaesque" on the cover probably pulled me in too.

The factory in the book is so huge it feels like a city of its own. It has its own river, its own bridge, and its own strange wildlife: lizards living in the laundry machines, nutria-like animals by the river, and black birds that seem to belong only to the factory. Inside it, three people do jobs that nobody fully explains to them. One shreds paper all day, one proofreads documents without really knowing what they're for, and one is hired to research moss for a project that may or may not exist.

The characters felt very real to me, and very much of our time. They're stuck and a bit helpless, but somehow still trying to stay hopeful. One showed me the emptiness of arriving somewhere after "making it," another the feeling of being stuck in a place you don't think you deserve. The days blur together so much that you start losing track of time along with them. That's exactly what makes it unsettling.

Here's to being one of the white birds, bright and free and able to fly, in a world that keeps filling up with black ones. """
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
        "category": "SAP SD · Python · SQL (DuckDB) · Looker Studio",
        "title": "SAP Order-to-Cash Analysis: All You Need Cosmetics",
        "description": (
            "Investigated O2C delivery, warehouse, and return delays across ~34,000 orders "
            "and 638M TL revenue on SAP SD tables (VBAK, VBAP, LIKP, VBRK) via Python & "
            "DuckDB SQL, delivering Looker Studio insights and ~6.5M TL/year refund savings."
        ),
        "link": "https://github.com/BukrePakyildiz/sap-order-to-cash-analysis"
    },
    {
        "title": "Customer Segmentation & RFM Analysis",
        "category": "Data Analytics / Python",
        "description": "A large-scale customer segmentation and RFM analysis project built with Python, Pandas, and K-Means clustering.",
        "link": "https://github.com/BukrePakyildiz/bank-customer-segmentation"
    },
    {
        "title": "Personal Flask Website",
        "category": "Web Development / Python",
        "description": "A Flask-based personal website where I share my thoughts, projects, and book notes.",
        "link": "https://github.com/BukrePakyildiz/personal-flask-website"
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

@app.route('/blog/<int:post_id>')
def post_detail(post_id):
    post = next((p for p in BLOG_POSTS if p["id"] == post_id), None)
    if post is None:
        abort(404)
    return render_template('post_detail.html', post=post)

@app.route('/publications')
def publications():
    return render_template('index.html')

@app.route('/certifications')
def certifications():
    return render_template('certifications.html')

@app.post('/api/chat')
def api_chat():
    if '/home/bukrep/mysite' not in sys.path:
        sys.path.insert(0, '/home/bukrep/mysite')
    from chat_helper import build_reply

    data = request.get_json(silent=True) or {}
    reply, err = build_reply(
        data.get('message', ''),
        blog_posts=BLOG_POSTS,
        projects=PROJECTS,
    )
    if err:
        return jsonify({'error': err}), 400
    return jsonify({'reply': reply})

if __name__ == '__main__':
    app.run()
