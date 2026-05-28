from flask import Flask, request, jsonify
import json
from datetime import datetime

app = Flask(__name__)

# Enhanced storage
feedback_data = []
detection_stats = {"total": 0, "phishing": 0, "safe": 0}
quiz_progress = {}


@app.route('/feedback', methods=['POST'])
def collect_feedback():
    data = request.json
    data['timestamp'] = datetime.now().isoformat()
    feedback_data.append(data)
    return jsonify({"message": "✅ Feedback saved! Thank you for helping improve PhishGuard."}), 200

@app.route('/feedback_stats', methods=['GET'])
def get_feedback_stats():
    total = len(feedback_data)
    helpful = sum(1 for f in feedback_data if f.get('helpful') == 'yes')
    return jsonify({
        "total": total,
        "helpful_rate": round((helpful/total)*100, 1) if total else 0,
        "recent": feedback_data[-5:] if feedback_data else []
    })


@app.route('/education', methods=['GET'])
def get_education_content():
    return jsonify({
        "title": "🛡️ Complete Phishing Awareness Guide",
        "description": "PhishGuard's comprehensive guide to recognizing, avoiding, and reporting phishing attacks.",
        "tips": [
            "Never click links in unsolicited emails/SMS - type URLs manually",
            "Check sender domain (support@paypa1.com ≠ paypal.com)", 
            "Urgent language = red flag (\"Act now or lose access!\")",
            "Enable 2FA everywhere - passwords alone aren't enough",
            "Hover over links to see real destination before clicking",
            "Report phishing to authorities (cybercrime.gov.in, FTC, etc.)"
        ],
        "stats": detection_stats
    })

@app.route('/quiz', methods=['GET'])
def get_quiz():
    return jsonify({
        "questions": [
            {
                "id": 1,
                "question": "You receive an email from 'support@paypa1.com' asking you to verify your account. What should you do?",
                "options": ["Click the link and verify immediately", "Delete the email — it's phishing (paypa1, not paypal)", "Call the number in the email", "Forward it to friends to warn them"],
                "correct": 1,
                "explanation": "Correct! \"paypa1.com\" uses the number 1 instead of the letter l — a classic typosquatting technique."
            },
            {
                "id": 2,
                "question": "Which of these URLs is MOST likely to be a phishing site?",
                "options": ["https://www.paypal.com/login", "https://paypal.secure-login.verify.com", "https://paypal.com/account", "https://www.paypal.com/security"],
                "correct": 1,
                "explanation": "The real domain is \"verify.com\", not PayPal. PayPal is just a subdomain — attackers use this trick to fool users."
            },
            {
                "id": 3,
                "question": "An email says 'Your account will be PERMANENTLY DELETED in 2 hours unless you click here.' What is this tactic called?",
                "options": ["Social Engineering", "Urgency Manipulation", "Baiting", "Pretexting"],
                "correct": 1,
                "explanation": "Urgency manipulation creates artificial time pressure to prevent you from thinking critically and verifying the message."
            },
            {
                "id": 4,
                "question": "You get a text: 'Your package is delayed. Track it: http://bit.ly/pkg-track'. What's the red flag?",
                "options": ["Packages are never delayed", "The link uses a URL shortener hiding the real destination", "SMS messages are always scams", "The grammar is too perfect"],
                "correct": 1,
                "explanation": "URL shorteners (bit.ly, tinyurl) hide the real destination. Legitimate shipping companies use their own branded domains."
            },
            {
                "id": 5,
                "question": "A pop-up says 'Your computer is infected! Call Microsoft Support: 1-800-XXXXXX'. What do you do?",
                "options": ["Call the number immediately", "Close the pop-up — Microsoft never displays phone numbers this way", "Download the suggested security software", "Screenshot and send to friends"],
                "correct": 1,
                "explanation": "This is a \"tech support scam.\" Microsoft never proactively contacts users via pop-ups with phone numbers."
            },
            {
                "id": 6,
                "question": "What does HTTPS in a website URL guarantee?",
                "options": ["The website is 100% safe and legitimate", "The connection is encrypted — but NOT that the site is trustworthy", "The site is government-approved", "Your data cannot be stolen"],
                "correct": 1,
                "explanation": "HTTPS only means your connection is encrypted. Phishing sites can and do use HTTPS — always verify the domain name too."
            }
        ]
    })

@app.route('/scanner_rules', methods=['GET'])
def get_scanner_rules():
    return jsonify({
        "rules": {
            "high_risk": ["No HTTPS", "URL shorteners (bit.ly)", "IP addresses", "Typosquatting"],
            "medium_risk": ["Suspicious keywords (login/verify)", "Brand impersonation"],
            "low_risk": ["HTTPS but unknown domain"]
        }
    })

@app.route('/stats', methods=['GET'])
def get_stats():
    return jsonify(detection_stats)

@app.route('/detection', methods=['POST'])
def record_detection():
    global detection_stats
    data = request.json
    detection_stats["total"] += 1
    if data.get("is_phishing"):
        detection_stats["phishing"] += 1
    else:
        detection_stats["safe"] += 1
    return jsonify({"status": "recorded", "stats": detection_stats})


if __name__ == '__main__':
    app.run(debug=True)
