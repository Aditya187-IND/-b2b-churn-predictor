from flask import Flask, render_template_string, request, redirect, url_for

app = Flask(__name__)

# ==========================================
# 1. OUR MINI DATABASE (Pre-loaded so it ain't empty!)
# ==========================================
clients_db = [
    {"client_id": "Amazon B2B", "avg_cycle": 14, "days_since_last": 10},
    {"client_id": "Stark Industries", "avg_cycle": 30, "days_since_last": 45},
    {"client_id": "Wayne Enterprises", "avg_cycle": 90, "days_since_last": 120}
]

# ==========================================
# 2. THE BIG BRAIN PYTHON LOGIC 🧠
# ==========================================
def analyze_churn_risk(clients):
    analyzed_data = []
    
    for c in clients:
        avg_cycle = float(c['avg_cycle'])
        days_since_last = float(c['days_since_last'])
        
        # Risk threshold: 25% past their usual buying cycle
        risk_threshold = avg_cycle * 1.25
        is_at_risk = days_since_last > risk_threshold
        
        if is_at_risk:
            status = "Gonna bounce 🏃"
            # Getting super specific with the intervention!
            if days_since_last > (avg_cycle * 2):
                action = "Code Red! Call their CEO rn 🚨"
            else:
                action = "Throw 'em a 10% discount! 💸"
        else:
            status = "Chillin 😎"
            action = "Nah, we good"
            
        analyzed_data.append({
            "client_id": c['client_id'],
            "avg_cycle": int(avg_cycle),
            "days_since_last": int(days_since_last),
            "status": status,
            "recommended_action": action
        })
        
    # Sort it so the risky folks are always at the top of the list
    return sorted(analyzed_data, key=lambda x: x['status'] == 'Chillin 😎')

# ==========================================
# 3. THE FRONTEND UI (With Chart.js & Gradients 🔥)
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>B2B Churn Radar 📡</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Pulled in Chart.js for sick visual data -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body class="bg-slate-100 text-slate-800 font-sans min-h-screen flex flex-col">
    
    <!-- Fancy Header -->
    <div class="bg-gradient-to-r from-blue-600 to-indigo-700 pb-24 pt-10 px-8 shadow-lg">
        <div class="max-w-6xl mx-auto flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
            <div>
                <h1 class="text-4xl font-extrabold text-white tracking-tight">The "Who's Ghosting Us" Radar 📡</h1>
                <p class="text-blue-100 mt-2 text-lg">Stop losing money. Catch bouncing clients before they leave.</p>
            </div>
            <div class="text-left md:text-right">
                <p class="text-white font-bold text-3xl">${{ clients|length * 15000 }}</p>
                <p class="text-blue-200 text-sm uppercase tracking-wide font-bold">Revenue Protected MTD</p>
            </div>
        </div>
    </div>

    <!-- Main Content overlaps the header -->
    <div class="max-w-6xl mx-auto w-full -mt-16 px-4 sm:px-8 pb-12 grid grid-cols-1 lg:grid-cols-3 gap-8 flex-grow">
        
        <!-- Left Column: The Form & Chart -->
        <div class="lg:col-span-1 space-y-8">
            
            <!-- Quick Chart -->
            <div class="bg-white p-6 rounded-2xl shadow-xl border border-gray-100">
                <h3 class="text-lg font-bold text-slate-800 mb-2">Portfolio Health</h3>
                <div class="relative h-48 w-full flex justify-center">
                    <canvas id="churnChart"></canvas>
                </div>
            </div>

            <!-- Form to add new clients -->
            <div class="bg-white p-6 rounded-2xl shadow-xl border border-gray-100">
                <h3 class="text-lg font-bold text-slate-800 mb-4">🧪 Test a New Client</h3>
                <form action="/add" method="POST" class="space-y-4">
                    <div>
                        <label class="block text-xs font-semibold text-slate-500 uppercase mb-1">Company Name</label>
                        <input type="text" name="client_id" required placeholder="e.g. Netflix" class="w-full p-3 bg-slate-50 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none transition">
                    </div>
                    <div class="flex gap-4">
                        <div class="flex-1">
                            <label class="block text-xs font-semibold text-slate-500 uppercase mb-1">Usual Cycle</label>
                            <input type="number" name="avg_cycle" required placeholder="Days" min="1" class="w-full p-3 bg-slate-50 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none transition">
                        </div>
                        <div class="flex-1">
                            <label class="block text-xs font-semibold text-slate-500 uppercase mb-1">Days Since</label>
                            <input type="number" name="days_since_last" required placeholder="Days" min="0" class="w-full p-3 bg-slate-50 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none transition">
                        </div>
                    </div>
                    <button type="submit" class="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold py-3 px-6 rounded-lg shadow-md transition transform hover:-translate-y-0.5">
                        Run the AI Math 🧠
                    </button>
                </form>
            </div>
        </div>

        <!-- Right Column: The Data Table -->
        <div class="lg:col-span-2">
            <div class="bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden h-full">
                <div class="overflow-x-auto">
                    <table class="min-w-full divide-y divide-gray-200">
                        <thead class="bg-slate-50">
                            <tr>
                                <th class="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">Client & Stats</th>
                                <th class="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">Vibe Check</th>
                                <th class="px-6 py-4 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">Action Plan</th>
                                <th class="px-4 py-4 text-center"></th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-100">
                            {% if clients|length == 0 %}
                            <tr><td colspan="4" class="px-6 py-12 text-center text-slate-400">All quiet. Add a client to see the magic.</td></tr>
                            {% endif %}
                            
                            {% for client in clients %}
                            <tr class="hover:bg-slate-50 transition duration-150">
                                <td class="px-6 py-4">
                                    <div class="font-bold text-slate-800 text-lg">{{ client.client_id }}</div>
                                    <div class="text-sm text-slate-500">Buys every <span class="font-semibold">{{ client.avg_cycle }}</span> days. Last seen <span class="font-semibold">{{ client.days_since_last }}</span> days ago.</div>
                                </td>
                                <td class="px-6 py-4 whitespace-nowrap">
                                    {% if client.status == 'Gonna bounce 🏃' %}
                                        <span class="px-3 py-1.5 inline-flex text-xs font-bold rounded-lg bg-rose-100 text-rose-700 border border-rose-200 shadow-sm animate-pulse">{{ client.status }}</span>
                                    {% else %}
                                        <span class="px-3 py-1.5 inline-flex text-xs font-bold rounded-lg bg-emerald-100 text-emerald-700 border border-emerald-200 shadow-sm">{{ client.status }}</span>
                                    {% endif %}
                                </td>
                                <td class="px-6 py-4">
                                    {% if client.status == 'Gonna bounce 🏃' %}
                                        <span class="text-xs bg-indigo-50 text-indigo-700 font-bold px-3 py-1.5 rounded-lg border border-indigo-200 inline-block shadow-sm">{{ client.recommended_action }}</span>
                                    {% else %}
                                        <span class="text-xs text-slate-400 font-medium italic">{{ client.recommended_action }}</span>
                                    {% endif %}
                                </td>
                                <td class="px-4 py-4 text-center">
                                    <form action="/delete/{{ client.client_id }}" method="POST" class="inline">
                                        <button type="submit" class="text-slate-300 hover:text-rose-500 font-bold p-2 transition rounded-full hover:bg-rose-50" title="Delete Client">✕</button>
                                    </form>
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

    </div>

    <!-- Script to draw the chart dynamically based on our Python data! -->
    <script>
        // Use Jinja to inject the python counts directly into javascript
        const total = {{ clients|length }};
        const bouncing = {{ clients|selectattr("status", "equalto", "Gonna bounce 🏃")|list|length }};
        const chillin = total - bouncing;

        const ctx = document.getElementById('churnChart').getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Healthy 😎', 'At Risk 🏃'],
                datasets: [{
                    data: [chillin, bouncing],
                    backgroundColor: ['#10b981', '#f43f5e'], // Tailwind emerald and rose colors
                    borderWidth: 0,
                    hoverOffset: 4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { usePointStyle: true, boxWidth: 8, font: {family: "'Inter', sans-serif"} } }
                },
                cutout: '75%' // Makes the donut hole bigger
            }
        });
    </script>
</body>
</html>
"""

# ==========================================
# 4. SERVER ROUTING (Handling the forms!)
# ==========================================
@app.route('/')
def dashboard():
    # Pass our current list of clients through the math engine
    risk_data = analyze_churn_risk(clients_db)
    # Render the HTML and pass the data into it
    return render_template_string(HTML_TEMPLATE, clients=risk_data)

@app.route('/add', methods=['POST'])
def add_client():
    # Grab the data the user typed into the form
    new_client = {
        "client_id": request.form['client_id'],
        "avg_cycle": int(request.form['avg_cycle']),
        "days_since_last": int(request.form['days_since_last'])
    }
    # Save it to our database list
    clients_db.append(new_client)
    # Refresh the dashboard to see the new data
    return redirect(url_for('dashboard'))

@app.route('/delete/<client_id>', methods=['POST'])
def delete_client(client_id):
    global clients_db
    # Rebuild the list, leaving out the client we want to delete
    clients_db = [c for c in clients_db if c['client_id'] != client_id]
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    print("🚀 Firing up the final interactive web app! Let's goooo...")
    app.run(debug=True, port=5000)