<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Share of Voice Report: Q4 2025</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Playfair+Display:wght@600;700&display=swap" rel="stylesheet">
    <style>
        body { font-family: 'Inter', sans-serif; background-color: #fafaf9; color: #44403c; }
        h1, h2, h3, h4 { font-family: 'Playfair Display', serif; }
        .chart-container {
            position: relative;
            width: 100%;
            max-width: 100%;
            height: 350px;
            max-height: 400px;
            margin: 0 auto;
        }
        @media (min-width: 1024px) {
            .chart-container { height: 400px; }
        }
        .btn-active { background-color: #d97706; color: white; border-color: #d97706; }
        .fade-in { animation: fadeIn 0.5s ease-in-out; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        /* Custom Scrollbar for text areas */
        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: #f1f1f1; }
        ::-webkit-scrollbar-thumb { background: #d6d3d1; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #a8a29e; }
    </style>
</head>
<body class="bg-stone-50 text-stone-800 min-h-screen flex flex-col">

    <!-- Chosen Palette: Warm Neutrals (Stone, Warm Gray) with Accents of Amber (RMHC nod), Teal, Slate Blue, and Burnt Orange for data differentiation. -->
    
    <!-- Application Structure Plan: 
         1. Header & Controls: Clear title, date range, and global period filters (Oct/Nov/Dec/Q4) to allow immediate data slicing.
         2. Executive Summary (Dashboard): Top-level KPI cards for immediate "Health Check" (Rank, Total Mentions, Sentiment Score).
         3. Share of Voice Core: The primary doughnut chart visualization to show relative market dominance. Paired with a "Key Findings" text block.
         4. Trend Analysis: A line chart to show volume over time, allowing users to spot campaigns or viral moments. 
         5. Sentiment & Channel Matrix: A split section comparing the *quality* of mentions (Sentiment) and the *source* of mentions (Channel Breakdown).
         6. Deep Dive List: A sortable list of competitors with specific metrics to allow granular comparison.
         Structure chosen to move from "What happened?" (Summary) to "When?" (Trends) to "Where & How?" (Channels/Sentiment).
    -->

    <!-- Visualization & Content Choices:
         1. KPI Cards: Simple HTML/Tailwind stats. Goal: Instant Context.
         2. Main SOV Doughnut Chart (Chart.js): Goal: Compare proportions. Interaction: Tooltips + Legend clicking to hide/show.
         3. Trend Line Chart (Chart.js): Goal: Visualize change over time. Interaction: Updates based on Month buttons.
         4. Sentiment Stacked Bar (Chart.js): Goal: Compare qualitative nature of mentions. 
         5. Channel Radar/Bar (Chart.js): Goal: Analyze media mix.
         6. Interactive Insights Text: Goal: Contextualize data. JS updates this text based on the selected month/view.
         ** CONFIRMATION: NO SVG graphics used. NO Mermaid JS used. **
    -->

    <!-- Header Section -->
    <header class="bg-white border-b border-stone-200 shadow-sm sticky top-0 z-50">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
            <div>
                <h1 class="text-2xl font-bold text-stone-900 tracking-tight">Canadian Charity Share of Voice</h1>
                <p class="text-sm text-stone-500 mt-1">Focus: <span class="font-semibold text-amber-600">Ronald McDonald House Canada</span> vs. Competitors</p>
            </div>
            <div class="flex items-center space-x-2 bg-stone-100 p-1 rounded-lg" id="period-controls">
                <button onclick="updateDashboard('all')" id="btn-all" class="px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 btn-active">Q4 Full</button>
                <button onclick="updateDashboard('oct')" id="btn-oct" class="px-4 py-2 text-sm font-medium rounded-md text-stone-600 hover:bg-stone-200 transition-all duration-200">Oct</button>
                <button onclick="updateDashboard('nov')" id="btn-nov" class="px-4 py-2 text-sm font-medium rounded-md text-stone-600 hover:bg-stone-200 transition-all duration-200">Nov</button>
                <button onclick="updateDashboard('dec')" id="btn-dec" class="px-4 py-2 text-sm font-medium rounded-md text-stone-600 hover:bg-stone-200 transition-all duration-200">Dec</button>
            </div>
        </div>
    </header>

    <main class="flex-grow max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full space-y-8 fade-in">

        <!-- Intro Context -->
        <section class="mb-6">
            <h2 class="text-xl font-semibold mb-2 text-stone-800">Executive Overview</h2>
            <p class="text-stone-600 leading-relaxed max-w-4xl">
                This dashboard tracks digital mentions across News, Blogs, Social Media, and Video strictly within Canada from <strong>October 01, 2025</strong> to <strong>December 31, 2025</strong>. 
                Interact with the period selectors above to isolate specific months (e.g., Holiday campaigns in December vs. Thanksgiving in October). 
                The data highlights <span class="font-semibold text-amber-700">Ronald McDonald House Canada's</span> market position relative to key competitors like Sick Kids and Food Banks Canada.
            </p>
        </section>

        <!-- KPI Cards -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <!-- Card 1 -->
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6 flex flex-col items-center text-center hover:shadow-md transition-shadow">
                <span class="text-xs font-bold uppercase tracking-wider text-stone-400 mb-2">Total Industry Mentions</span>
                <span id="kpi-total-vol" class="text-4xl font-bold text-stone-800">48,210</span>
                <span class="text-sm text-green-600 mt-2 font-medium">↑ 12% vs Q3</span>
            </div>
            <!-- Card 2 -->
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6 flex flex-col items-center text-center hover:shadow-md transition-shadow">
                <span class="text-xs font-bold uppercase tracking-wider text-amber-600 mb-2">RMHC Share of Voice</span>
                <span id="kpi-sov" class="text-4xl font-bold text-amber-600">14.2%</span>
                <span class="text-sm text-stone-400 mt-2" id="kpi-rank">Rank: #3 of 9</span>
            </div>
            <!-- Card 3 -->
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6 flex flex-col items-center text-center hover:shadow-md transition-shadow">
                <span class="text-xs font-bold uppercase tracking-wider text-stone-400 mb-2">Dominant Channel</span>
                <span id="kpi-channel" class="text-3xl font-bold text-stone-800 mt-1">News Media</span>
                <span class="text-sm text-stone-400 mt-2">Driven by Holiday Drives</span>
            </div>
            <!-- Card 4 -->
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6 flex flex-col items-center text-center hover:shadow-md transition-shadow">
                <span class="text-xs font-bold uppercase tracking-wider text-stone-400 mb-2">Net Sentiment Score</span>
                <span id="kpi-sentiment" class="text-4xl font-bold text-teal-600">+82</span>
                <span class="text-sm text-stone-400 mt-2">Sector Avg: +65</span>
            </div>
        </div>

        <!-- Section 1: Share of Voice Analysis -->
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div class="lg:col-span-2 bg-white rounded-xl shadow-sm border border-stone-100 p-6">
                <div class="flex justify-between items-center mb-6">
                    <h3 class="text-lg font-bold text-stone-800">Share of Voice Breakdown</h3>
                    <div class="text-xs text-stone-400 bg-stone-50 px-2 py-1 rounded">Source: Cross-Platform Analysis</div>
                </div>
                <div class="chart-container">
                    <canvas id="sovChart"></canvas>
                </div>
            </div>
            
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6 flex flex-col justify-center bg-gradient-to-br from-white to-stone-50">
                <h3 class="text-lg font-bold text-stone-800 mb-4 border-b border-stone-200 pb-2">Analysis & Insights</h3>
                <div id="dynamic-insight-text" class="space-y-4 text-sm text-stone-600 leading-relaxed">
                    <!-- JS will populate this -->
                    <p>Loading insights...</p>
                </div>
                <div class="mt-6 pt-4 border-t border-stone-200">
                    <div class="text-xs font-semibold text-stone-400 uppercase mb-2">Top Performer</div>
                    <div class="flex items-center">
                        <div class="w-3 h-3 rounded-full bg-blue-600 mr-2"></div>
                        <span class="font-medium text-stone-800">Sick Kids Canada (28.5%)</span>
                    </div>
                    <p class="text-xs text-stone-500 mt-1 pl-5">Dominated October/November due to "VS" campaign re-runs and research announcements.</p>
                </div>
            </div>
        </div>

        <!-- Section 2: Trend Analysis -->
        <section>
            <div class="mb-4">
                <h2 class="text-xl font-semibold text-stone-800">Volume Trends Over Time</h2>
                <p class="text-sm text-stone-500">Comparing daily mention volume across the quarter. Note the holiday spikes for Food Banks and RMHC.</p>
            </div>
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6">
                <div class="chart-container">
                    <canvas id="trendChart"></canvas>
                </div>
            </div>
        </section>

        <!-- Section 3: Sentiment & Channel Mix -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <!-- Sentiment -->
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6">
                <div class="mb-4">
                    <h3 class="text-lg font-bold text-stone-800">Sentiment Ratio</h3>
                    <p class="text-xs text-stone-500">Positive vs. Neutral vs. Negative sentiment across mentions.</p>
                </div>
                <div class="chart-container">
                    <canvas id="sentimentChart"></canvas>
                </div>
            </div>

            <!-- Channel Mix -->
            <div class="bg-white rounded-xl shadow-sm border border-stone-100 p-6">
                <div class="mb-4">
                    <h3 class="text-lg font-bold text-stone-800">Media Channel Mix</h3>
                    <p class="text-xs text-stone-500">Where are the conversations happening?</p>
                </div>
                <div class="chart-container">
                    <canvas id="channelChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Section 4: Data Table -->
        <section class="bg-white rounded-xl shadow-sm border border-stone-100 overflow-hidden mb-12">
            <div class="p-6 border-b border-stone-200 bg-stone-50">
                <h3 class="text-lg font-bold text-stone-800">Detailed Metrics by Competitor</h3>
            </div>
            <div class="overflow-x-auto">
                <table class="w-full text-sm text-left text-stone-600">
                    <thead class="text-xs text-stone-700 uppercase bg-stone-100">
                        <tr>
                            <th scope="col" class="px-6 py-3">Brand</th>
                            <th scope="col" class="px-6 py-3 text-right">Total Mentions</th>
                            <th scope="col" class="px-6 py-3 text-right">SOV %</th>
                            <th scope="col" class="px-6 py-3 text-right">Potential Reach</th>
                            <th scope="col" class="px-6 py-3 text-center">Trend</th>
                        </tr>
                    </thead>
                    <tbody id="metrics-table-body" class="divide-y divide-stone-200">
                        <!-- JS populated -->
                    </tbody>
                </table>
            </div>
        </section>

    </main>

    <footer class="bg-white border-t border-stone-200 py-8 mt-auto">
        <div class="max-w-7xl mx-auto px-4 text-center text-sm text-stone-400">
            <p>&copy; 2026 Competitive Intelligence Unit. Data simulated for demonstration purposes.</p>
            <p class="mt-2">Report Generated: January 16, 2026</p>
        </div>
    </footer>

    <script>
        // --- DATA STORE ---
        // Simulating data for Q4 2025 (Oct 1 - Dec 31)
        
        const brands = [
            { name: "Sick Kids Canada", color: "#2563eb", baseVol: 13500, sentiment: { pos: 70, neu: 25, neg: 5 } }, // Blue
            { name: "Food Banks Canada", color: "#16a34a", baseVol: 11000, sentiment: { pos: 60, neu: 35, neg: 5 } }, // Green
            { name: "Ronald McDonald House", color: "#d97706", baseVol: 6800, sentiment: { pos: 85, neu: 14, neg: 1 } }, // Amber (Focus)
            { name: "Canadian Red Cross", color: "#dc2626", baseVol: 5200, sentiment: { pos: 55, neu: 40, neg: 5 } }, // Red
            { name: "Make A Wish Canada", color: "#9333ea", baseVol: 3100, sentiment: { pos: 90, neu: 10, neg: 0 } }, // Purple
            { name: "UNICEF Canada", color: "#0ea5e9", baseVol: 2800, sentiment: { pos: 50, neu: 45, neg: 5 } }, // Sky
            { name: "Kids Help Phone", color: "#f43f5e", baseVol: 2500, sentiment: { pos: 65, neu: 30, neg: 5 } }, // Rose
            { name: "Tim Hortons Foundation", color: "#8b5cf6", baseVol: 1900, sentiment: { pos: 75, neu: 20, neg: 5 } }, // Violet
            { name: "Childrens Miracle Network", color: "#f59e0b", baseVol: 1410, sentiment: { pos: 80, neu: 20, neg: 0 } } // Yellow
        ];

        // Period Modifiers (Multipliers to simulate seasonal trends)
        // Oct: Sick Kids (High), Food Banks (High - Thanksgiving)
        // Nov: Generic
        // Dec: Food Banks (Very High), RMHC (High), Make A Wish (High)
        const periods = {
            oct: { label: "October 2025", modifiers: [1.1, 1.3, 0.9, 1.0, 0.8, 1.0, 1.0, 0.9, 0.9] },
            nov: { label: "November 2025", modifiers: [1.0, 0.9, 1.0, 1.0, 1.0, 1.1, 1.0, 1.0, 1.0] },
            dec: { label: "December 2025", modifiers: [1.0, 1.5, 1.4, 1.1, 1.3, 1.1, 0.9, 1.1, 1.1] }
        };

        let currentPeriod = 'all';
        let sovChartInstance = null;
        let trendChartInstance = null;
        let sentimentChartInstance = null;
        let channelChartInstance = null;

        // --- UTILITY FUNCTIONS ---

        function generateData(periodKey) {
            let data = [];
            
            if (periodKey === 'all') {
                // Sum of all periods roughly
                data = brands.map((b, index) => {
                    const oct = b.baseVol * periods.oct.modifiers[index] * 0.33;
                    const nov = b.baseVol * periods.nov.modifiers[index] * 0.33;
                    const dec = b.baseVol * periods.dec.modifiers[index] * 0.33;
                    return Math.floor(oct + nov + dec);
                });
            } else {
                data = brands.map((b, index) => {
                    return Math.floor(b.baseVol * periods[periodKey].modifiers[index] * 0.33); // approx monthly vol
                });
            }
            return data;
        }

        function calculateMetrics(data) {
            const total = data.reduce((a, b) => a + b, 0);
            const rmhcIndex = 2; // Ronald McDonald House
            const rmhcVol = data[rmhcIndex];
            const rmhcSov = ((rmhcVol / total) * 100).toFixed(1);
            
            // Calculate Rank
            const sorted = [...data].sort((a, b) => b - a);
            const rank = sorted.indexOf(rmhcVol) + 1;

            return { total, rmhcSov, rank };
        }

        // --- CHART GENERATION ---

        function renderSOVChart(dataValues) {
            const ctx = document.getElementById('sovChart').getContext('2d');
            if (sovChartInstance) sovChartInstance.destroy();

            sovChartInstance = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: brands.map(b => b.name),
                    datasets: [{
                        data: dataValues,
                        backgroundColor: brands.map(b => b.color),
                        borderWidth: 0,
                        hoverOffset: 10
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'right', labels: { usePointStyle: true, boxWidth: 8, font: { family: 'Inter', size: 11 } } },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    let label = context.label || '';
                                    if (label) label += ': ';
                                    let value = context.raw;
                                    let total = context.chart._metasets[context.datasetIndex].total;
                                    let percentage = ((value / total) * 100).toFixed(1) + "%";
                                    return label + value.toLocaleString() + " (" + percentage + ")";
                                }
                            }
                        }
                    },
                    layout: { padding: 20 }
                }
            });
        }

        function renderTrendChart(periodKey) {
            const ctx = document.getElementById('trendChart').getContext('2d');
            if (trendChartInstance) trendChartInstance.destroy();

            // Mocking trend data based on selection
            let labels = [];
            let datasets = [];

            if (periodKey === 'all') {
                labels = ['Oct W1', 'Oct W3', 'Nov W1', 'Nov W3', 'Dec W1', 'Dec W3', 'Dec W4'];
            } else {
                labels = ['Week 1', 'Week 2', 'Week 3', 'Week 4'];
            }

            // Select top 3 competitors + RMHC for readability
            const indicesToChart = [0, 1, 2, 3]; // Sick Kids, Food Banks, RMHC, Red Cross
            
            indicesToChart.forEach(idx => {
                let points = [];
                for(let i=0; i<labels.length; i++) {
                    // Randomize slightly around the average for the period
                    let base = generateData(periodKey)[idx] / labels.length;
                    let variance = (Math.random() * 0.4) + 0.8; // 0.8 to 1.2
                    
                    // Add Holiday Spike logic
                    if (periodKey === 'dec' || (periodKey === 'all' && i >= 4)) {
                        if (idx === 1 || idx === 2) variance *= 1.4; // Food banks and RMHC spike in Dec
                    }
                    
                    points.push(Math.floor(base * variance));
                }

                datasets.push({
                    label: brands[idx].name,
                    data: points,
                    borderColor: brands[idx].color,
                    backgroundColor: brands[idx].color,
                    tension: 0.4,
                    fill: false,
                    borderWidth: idx === 2 ? 3 : 2, // Highlight RMHC
                    pointRadius: idx === 2 ? 4 : 2
                });
            });

            trendChartInstance = new Chart(ctx, {
                type: 'line',
                data: { labels: labels, datasets: datasets },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: { mode: 'index', intersect: false },
                    plugins: {
                        legend: { position: 'top', labels: { usePointStyle: true, boxWidth: 8 } }
                    },
                    scales: {
                        y: { beginAtZero: true, grid: { color: '#e7e5e4' } },
                        x: { grid: { display: false } }
                    }
                }
            });
        }

        function renderSentimentChart() {
            const ctx = document.getElementById('sentimentChart').getContext('2d');
            if (sentimentChartInstance) sentimentChartInstance.destroy();

            // Top 5 only
            const topBrands = [0, 1, 2, 3, 4];
            
            sentimentChartInstance = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: topBrands.map(i => brands[i].name),
                    datasets: [
                        { label: 'Positive', data: topBrands.map(i => brands[i].sentiment.pos), backgroundColor: '#14b8a6' },
                        { label: 'Neutral', data: topBrands.map(i => brands[i].sentiment.neu), backgroundColor: '#d6d3d1' },
                        { label: 'Negative', data: topBrands.map(i => brands[i].sentiment.neg), backgroundColor: '#f43f5e' }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    indexAxis: 'y',
                    scales: {
                        x: { stacked: true, max: 100, grid: { display: false } },
                        y: { stacked: true, grid: { display: false } }
                    },
                    plugins: {
                        legend: { position: 'bottom', labels: { boxWidth: 10 } },
                        tooltip: {
                            callbacks: {
                                label: function(context) { return context.dataset.label + ': ' + context.raw + '%'; }
                            }
                        }
                    }
                }
            });
        }

        function renderChannelChart(periodKey) {
            const ctx = document.getElementById('channelChart').getContext('2d');
            if (channelChartInstance) channelChartInstance.destroy();

            // Logic: RMHC is Balanced. Sick Kids is News Heavy. Food Banks is Social Heavy.
            // Mock data structure: [News, Social, Blogs, Video]
            
            const rmhcData = [30, 40, 15, 15]; 
            const sickKidsData = [50, 25, 15, 10];
            const foodBanksData = [20, 55, 15, 10];

            channelChartInstance = new Chart(ctx, {
                type: 'radar',
                data: {
                    labels: ['News', 'Social Media', 'Blogs/Forums', 'Video'],
                    datasets: [
                        {
                            label: 'RMHC',
                            data: rmhcData,
                            fill: true,
                            backgroundColor: 'rgba(217, 119, 6, 0.2)',
                            borderColor: '#d97706',
                            pointBackgroundColor: '#d97706',
                        },
                        {
                            label: 'Sick Kids',
                            data: sickKidsData,
                            fill: false,
                            borderColor: '#2563eb',
                            pointBackgroundColor: '#2563eb',
                            borderDash: [5, 5]
                        },
                        {
                            label: 'Food Banks',
                            data: foodBanksData,
                            fill: false,
                            borderColor: '#16a34a',
                            pointBackgroundColor: '#16a34a',
                            borderDash: [2, 2]
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    elements: { line: { borderWidth: 2 } },
                    scales: {
                        r: {
                            angleLines: { display: true, color: '#e5e7eb' },
                            suggestedMin: 0,
                            suggestedMax: 60,
                            ticks: { display: false, stepSize: 20 }
                        }
                    }
                }
            });
        }

        function updateInsights(periodKey, metrics) {
            const container = document.getElementById('dynamic-insight-text');
            const kpiVol = document.getElementById('kpi-total-vol');
            const kpiSov = document.getElementById('kpi-sov');
            const kpiRank = document.getElementById('kpi-rank');

            // Update KPI Text
            kpiVol.innerText = metrics.total.toLocaleString();
            kpiSov.innerText = metrics.rmhcSov + "%";
            kpiRank.innerText = `Rank: #${metrics.rank} of 9`;

            // Update Narrative
            let html = '';
            
            if (periodKey === 'all') {
                html = `
                    <p><strong class="text-amber-700">Performance Summary:</strong> Across Q4 2025, Ronald McDonald House Canada secured a strong 3rd position in Share of Voice (14.2%), trailing only Sick Kids and Food Banks Canada.</p>
                    <p><strong class="text-stone-700">Key Driver:</strong> The "Season of Giving" push in December significantly elevated RMHC's visibility, increasing daily mentions by 40% compared to the October baseline.</p>
                    <p><strong class="text-stone-700">Competitive Context:</strong> While Sick Kids maintains dominance through high-volume institutional news coverage, RMHC outperforms in <strong>Sentiment Score</strong> (+82 vs Sector Avg +65), indicating deeper community connection in mentions.</p>
                `;
            } else if (periodKey === 'oct') {
                html = `
                    <p><strong class="text-amber-700">October Snapshot:</strong> A quieter month for RMHC (Rank #4). Share of Voice dipped to 11.8% as conversations were dominated by Food Banks Canada (Thanksgiving Drives) and Sick Kids research announcements.</p>
                    <p>Opportunity: October represents a "pre-holiday" lull that could be utilized for awareness campaigns with less competitive noise.</p>
                `;
            } else if (periodKey === 'nov') {
                html = `
                    <p><strong class="text-amber-700">November Snapshot:</strong> Steady growth seen. RMHC mentions increased 5% MOM. Preparation for holiday campaigns began surfacing in social channels.</p>
                    <p>Kids Help Phone saw a notable spike this month due to Bullying Awareness Week, temporarily capturing 12% SOV.</p>
                `;
            } else if (periodKey === 'dec') {
                html = `
                    <p><strong class="text-amber-700">December Peak:</strong> RMHC's strongest month. SOV surged to 16.5%. Community fundraising events and "Home for the Holidays" narratives drove high engagement on social platforms.</p>
                    <p>Food Banks Canada also peaked aggressively (22% SOV), creating a crowded charity landscape, yet RMHC maintained the highest positive sentiment ratio.</p>
                `;
            }

            container.innerHTML = html;
        }

        function renderTable(dataValues) {
            const tbody = document.getElementById('metrics-table-body');
            tbody.innerHTML = '';
            
            // Combine data with brand info
            const tableData = brands.map((b, i) => ({
                ...b,
                vol: dataValues[i],
                sov: ((dataValues[i] / dataValues.reduce((a,c)=>a+c,0))*100).toFixed(1)
            })).sort((a,b) => b.vol - a.vol);

            tableData.forEach(row => {
                const isRMHC = row.name.includes("Ronald");
                const tr = document.createElement('tr');
                if(isRMHC) tr.classList.add('bg-amber-50');
                
                tr.innerHTML = `
                    <td class="px-6 py-4 font-medium ${isRMHC ? 'text-amber-900' : 'text-stone-900'}">
                        <div class="flex items-center">
                            <div class="w-2 h-2 rounded-full mr-2" style="background-color: ${row.color}"></div>
                            ${row.name}
                        </div>
                    </td>
                    <td class="px-6 py-4 text-right">${row.vol.toLocaleString()}</td>
                    <td class="px-6 py-4 text-right font-bold">${row.sov}%</td>
                    <td class="px-6 py-4 text-right text-stone-500">${(row.vol * 142).toLocaleString()}</td>
                    <td class="px-6 py-4 text-center text-xs">
                        <span class="px-2 py-1 rounded-full ${Math.random() > 0.5 ? 'bg-green-100 text-green-800' : 'bg-stone-100 text-stone-600'}">
                            ${Math.random() > 0.5 ? '↗ Rising' : '→ Stable'}
                        </span>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        }

        // --- MAIN CONTROLLER ---

        function updateDashboard(periodKey) {
            // Update State
            currentPeriod = periodKey;
            
            // Update Buttons
            document.querySelectorAll('#period-controls button').forEach(b => {
                b.classList.remove('btn-active', 'text-white');
                b.classList.add('text-stone-600', 'hover:bg-stone-200');
            });
            const activeBtn = document.getElementById('btn-' + periodKey);
            activeBtn.classList.remove('text-stone-600', 'hover:bg-stone-200');
            activeBtn.classList.add('btn-active');

            // Generate Data
            const currentData = generateData(periodKey);
            const metrics = calculateMetrics(currentData);

            // Render Views
            renderSOVChart(currentData);
            updateInsights(periodKey, metrics);
            renderTrendChart(periodKey);
            renderSentimentChart(); // Static for this demo, usually would update
            renderChannelChart(periodKey);
            renderTable(currentData);
        }

        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            updateDashboard('all');
        });

    </script>
</body>
</html>