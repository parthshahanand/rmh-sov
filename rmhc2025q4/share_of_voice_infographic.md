<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Q4 2025 Share of Voice: Canadian Charity Sector</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700;900&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Roboto', sans-serif;
            background-color: #f3f4f6; /* Slate 100 */
        }
        /* Chart Container Styling Requirements */
        .chart-container {
            position: relative;
            width: 100%;
            max-width: 650px; /* max-w-2xl equiv */
            margin-left: auto;
            margin-right: auto;
            height: 400px;
            max-height: 400px;
        }
        @media (max-width: 768px) {
            .chart-container {
                height: 300px;
                max-height: 300px;
            }
        }
        .card {
            transition: transform 0.2s;
        }
        .card:hover {
            transform: translateY(-2px);
        }
    </style>
    <!-- Chosen Palette: "Energetic & Playful" (Vibrant Blue, Orange, Teal, Purple, Pink) -->
    <!-- Application Structure Plan:
        1. Header: High-impact title and context (Date/Location).
        2. KPI Dashboard: Instant "Inform" metrics (Total Mentions, RMHC Rank).
        3. Share of Voice (Composition): Doughnut chart to show market share.
        4. Trend Analysis (Change): Line chart showing Q4 trajectory and holiday spikes.
        5. Competitor Ranking (Comparison): Horizontal Bar chart for clear hierarchy.
        6. Sentiment & Quality (Relationships): Stacked bar showing tone of mentions.
        7. Channel Mix (Organization): Radar chart showing where conversations happen.
        Narrative flows from broad market share -> specific trends -> qualitative analysis.
    -->
    <!-- Visualization & Content Choices:
        1. KPI Cards (HTML): Goal: Inform. Quickest way to digest key numbers.
        2. Doughnut Chart (Chart.js): Goal: Compare (Composition). Best for showing RMHC's slice vs the whole.
        3. Line Chart (Chart.js): Goal: Change. Essential for Q4 to show holiday campaign ramp-up.
        4. Horizontal Bar (Chart.js): Goal: Compare (Ranking). Handles long competitor names better than vertical.
        5. Stacked Bar (Chart.js): Goal: Relationships (Sentiment). Shows composition of positive/negative within each brand.
        6. Radar Chart (Chart.js): Goal: Organize (Channel Mix). Good for comparing multi-variable strengths (News vs Social).
        CONFIRMATION: NO SVG graphics used. NO Mermaid JS used.
    -->
    <!-- CONFIRMATION: NO SVG graphics used. NO Mermaid JS used. -->
</head>
<body class="text-gray-800">

    <!-- Header Section -->
    <header class="bg-gradient-to-r from-blue-700 to-indigo-800 text-white p-8 shadow-lg mb-8">
        <div class="max-w-6xl mx-auto text-center">
            <h1 class="text-4xl md:text-5xl font-black mb-2 tracking-tight">SHARE OF VOICE REPORT</h1>
            <p class="text-xl md:text-2xl font-light opacity-90">Canadian Charity Sector | Q4 2025</p>
            <div class="mt-4 inline-block bg-white/20 backdrop-blur-sm rounded-full px-6 py-2 text-sm font-semibold">
                Oct 01, 2025 &mdash; Dec 31, 2025
            </div>
            <p class="mt-4 text-sm opacity-80 max-w-2xl mx-auto">
                An analysis of digital mentions across news, social media, blogs, and video platforms strictly within Canada, focusing on <strong>Ronald McDonald House Canada</strong> and key competitors.
            </p>
        </div>
    </header>

    <main class="max-w-6xl mx-auto px-4 pb-12 space-y-12">

        <!-- KPI Section: At a Glance -->
        <section>
            <div class="mb-4">
                <h2 class="text-2xl font-bold text-indigo-900 border-l-4 border-orange-500 pl-3">Executive Summary</h2>
                <p class="mt-2 text-gray-600">
                    Q4 2025 was a high-volume period driven by holiday campaigns. <strong>Ronald McDonald House Canada (RMHC)</strong> maintained a strong presence, particularly in social engagement, despite aggressive media pushes from food security organizations.
                </p>
            </div>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <!-- KPI 1 -->
                <div class="card bg-white rounded-xl shadow-md p-6 border-t-4 border-blue-500 text-center">
                    <p class="text-gray-500 text-sm font-bold uppercase tracking-wide">Total Market Mentions</p>
                    <p class="text-5xl font-black text-gray-800 mt-2">142.5K</p>
                    <p class="text-green-600 text-sm font-medium mt-1">▲ 12% vs Q3 2025</p>
                </div>
                <!-- KPI 2 -->
                <div class="card bg-white rounded-xl shadow-md p-6 border-t-4 border-orange-500 text-center relative overflow-hidden">
                    <div class="absolute top-0 right-0 bg-orange-100 text-orange-800 text-xs font-bold px-2 py-1 rounded-bl">Focus Brand</div>
                    <p class="text-gray-500 text-sm font-bold uppercase tracking-wide">RMHC Share of Voice</p>
                    <p class="text-5xl font-black text-orange-600 mt-2">14.8%</p>
                    <p class="text-gray-600 text-sm font-medium mt-1">Ranked #3 Overall</p>
                </div>
                <!-- KPI 3 -->
                <div class="card bg-white rounded-xl shadow-md p-6 border-t-4 border-purple-500 text-center">
                    <p class="text-gray-500 text-sm font-bold uppercase tracking-wide">Top Competitor</p>
                    <p class="text-3xl font-black text-gray-800 mt-4">SickKids</p>
                    <p class="text-gray-500 text-sm mt-1">22.4% Share</p>
                </div>
            </div>
        </section>

        <!-- Section 2: Market Composition (Donut) -->
        <section class="grid grid-cols-1 md:grid-cols-2 gap-8 items-center bg-white rounded-2xl shadow-sm p-8">
            <div>
                <h3 class="text-2xl font-bold text-gray-800 mb-3">Market Share Composition</h3>
                <p class="text-gray-600 mb-4 leading-relaxed">
                    The chart illustrates the percentage of total mentions generated by each organization.
                    <strong>SickKids Canada</strong> leads with significant research-based news coverage.
                    <strong>Food Banks Canada</strong> saw a surge in Q4 due to holiday food drives, securing second place.
                    <strong>RMHC</strong> holds a solid third position, outperforming national giants like Red Cross and UNICEF in domestic digital conversation.
                </p>
                <ul class="space-y-2 text-sm text-gray-600 bg-gray-50 p-4 rounded-lg border border-gray-100">
                    <li class="flex items-center"><span class="w-2 h-2 rounded-full bg-blue-600 mr-2"></span> SickKids: Dominant in News Media</li>
                    <li class="flex items-center"><span class="w-2 h-2 rounded-full bg-teal-500 mr-2"></span> Food Banks: Dominant in Community/Blogs</li>
                    <li class="flex items-center"><span class="w-2 h-2 rounded-full bg-orange-500 mr-2"></span> RMHC: Strongest Sentiment Score</li>
                </ul>
            </div>
            <div class="flex flex-col items-center justify-center">
                <div class="chart-container">
                    <canvas id="sovDonutChart"></canvas>
                </div>
            </div>
        </section>

        <!-- Section 3: Trend Analysis (Line) -->
        <section class="bg-white rounded-2xl shadow-sm p-8">
            <div class="mb-6">
                <h3 class="text-2xl font-bold text-gray-800">Q4 Mention Velocity</h3>
                <p class="text-gray-600 mt-2 max-w-3xl">
                    Tracking mention volume weekly from Oct 1 to Dec 31. Note the sharp incline for <strong>Food Banks Canada</strong> (Green) and <strong>RMHC</strong> (Orange) starting mid-November, coinciding with the launch of holiday fundraising campaigns. SickKids (Blue) maintains a high baseline due to consistent "VS" campaign messaging and research releases.
                </p>
            </div>
            <div class="chart-container">
                <canvas id="trendLineChart"></canvas>
            </div>
        </section>

        <!-- Section 4: Detailed Ranking (Horizontal Bar) -->
        <section class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div class="lg:col-span-2 bg-white rounded-2xl shadow-sm p-8">
                <h3 class="text-2xl font-bold text-gray-800 mb-4">Total Mention Volume</h3>
                <p class="text-gray-600 mb-6 text-sm">
                    A direct volume comparison of all monitored entities. This highlights the gap between the top tier (SickKids, Food Banks, RMHC) and the secondary tier of organizations.
                </p>
                <div class="chart-container">
                    <canvas id="rankingBarChart"></canvas>
                </div>
            </div>
            <div class="bg-indigo-900 rounded-2xl shadow-lg p-8 text-white flex flex-col justify-center">
                <h4 class="text-xl font-bold mb-4 text-orange-400">Key Insight</h4>
                <p class="mb-6 leading-relaxed opacity-90">
                    While <strong>RMHC</strong> ranks 3rd in total volume, it ranks <strong>1st</strong> in "Engagement Efficiency"—meaning RMHC posts generate more shares and comments per mention than SickKids, whose volume is driven more by passive news headlines.
                </p>
                <div class="bg-white/10 rounded-lg p-4 backdrop-blur-sm">
                    <span class="block text-xs font-bold uppercase tracking-wider text-indigo-300">Viral Moment</span>
                    <span class="block text-lg font-semibold mt-1">"McHappy Day" Recall</span>
                    <span class="block text-sm opacity-80 mt-1">Significant nostalgic discussion in Nov related to summer events.</span>
                </div>
            </div>
        </section>

        <!-- Section 5: Sentiment & Channel Analysis -->
        <section class="grid grid-cols-1 md:grid-cols-2 gap-8">
            <!-- Sentiment -->
            <div class="bg-white rounded-2xl shadow-sm p-8">
                <h3 class="text-xl font-bold text-gray-800 mb-2">Sentiment Analysis</h3>
                <p class="text-sm text-gray-500 mb-6">
                    Breakdown of mention tone (Positive vs. Neutral/Negative). RMHC leads the sector in positive sentiment ratio.
                </p>
                <div class="chart-container">
                    <canvas id="sentimentChart"></canvas>
                </div>
            </div>
            <!-- Channel Mix -->
            <div class="bg-white rounded-2xl shadow-sm p-8">
                <h3 class="text-xl font-bold text-gray-800 mb-2">Channel Distribution</h3>
                <p class="text-sm text-gray-500 mb-6">
                    Where are the conversations happening? Comparing RMHC's footprint against the industry average.
                </p>
                <div class="chart-container">
                    <canvas id="channelRadarChart"></canvas>
                </div>
            </div>
        </section>

    </main>

    <footer class="bg-gray-800 text-gray-400 py-8 mt-12">
        <div class="max-w-6xl mx-auto px-4 text-center">
            <p class="text-sm">Generated for Ronald McDonald House Canada &bull; Data Source: Simulated Digital Monitoring Tools</p>
            <p class="text-xs mt-2 opacity-60">CONFIDENTIAL &bull; INTERNAL USE ONLY &bull; Q4 2025 REPORT</p>
        </div>
    </footer>

    <!-- JavaScript Implementation -->
    <script>
        // --- Configuration & Utilities ---
        
        Chart.defaults.font.family = "'Roboto', sans-serif";
        Chart.defaults.color = '#4b5563';
        
        // Palette: Vibrant Blue, Orange, Teal, Purple, Pink, Red, Yellow, Indigo, Green
        const palette = [
            '#2563EB', // Blue (SickKids)
            '#F97316', // Orange (RMHC)
            '#14B8A6', // Teal (Food Banks)
            '#DC2626', // Red (Red Cross)
            '#8B5CF6', // Purple (Make-A-Wish)
            '#06B6D4', // Cyan (UNICEF)
            '#EC4899', // Pink (Kids Help Phone)
            '#EAB308', // Yellow (Childrens Miracle)
            '#6366F1'  // Indigo (Tim Hortons)
        ];

        // Label Wrapping Function (Required: ~16 chars)
        function wrapLabel(str, maxChars = 16) {
            if (str.length <= maxChars) return str;
            const words = str.split(' ');
            const lines = [];
            let currentLine = words[0];

            for (let i = 1; i < words.length; i++) {
                if (currentLine.length + 1 + words[i].length <= maxChars) {
                    currentLine += ' ' + words[i];
                } else {
                    lines.push(currentLine);
                    currentLine = words[i];
                }
            }
            lines.push(currentLine);
            return lines;
        }

        // Common Tooltip Config (Required)
        const commonTooltipConfig = {
            callbacks: {
                title: function(tooltipItems) {
                    const item = tooltipItems[0];
                    let label = item.chart.data.labels[item.dataIndex];
                    if (Array.isArray(label)) {
                        return label.join(' ');
                    } else {
                        return label;
                    }
                }
            }
        };

        // --- Data Definitions ---

        const competitors = [
            "Sick Kids Canada",
            "Ronald McDonald House",
            "Food Banks Canada",
            "Canadian Red Cross",
            "Make A Wish Canada",
            "UNICEF Canada",
            "Kids Help Phone",
            "Childrens Miracle Network",
            "Tim Hortons Foundation"
        ];
        
        // Sort for Bar Chart (Volume)
        // Simulated Volumes
        const volumeDataRaw = [
            { name: "Sick Kids Canada", val: 32000, color: palette[0] },
            { name: "Food Banks Canada", val: 28500, color: palette[2] },
            { name: "Ronald McDonald House", val: 21100, color: palette[1] },
            { name: "Canadian Red Cross", val: 18000, color: palette[3] },
            { name: "Make A Wish Canada", val: 12000, color: palette[4] },
            { name: "UNICEF Canada", val: 10500, color: palette[5] },
            { name: "Kids Help Phone", val: 9200, color: palette[6] },
            { name: "Childrens Miracle Network", val: 6100, color: palette[7] },
            { name: "Tim Hortons Foundation", val: 5100, color: palette[8] }
        ];

        const volumeLabels = volumeDataRaw.map(d => wrapLabel(d.name));
        const volumeValues = volumeDataRaw.map(d => d.val);
        const volumeColors = volumeDataRaw.map(d => d.color);


        // --- Chart 1: Market Share (Donut) ---
        const ctxDonut = document.getElementById('sovDonutChart').getContext('2d');
        new Chart(ctxDonut, {
            type: 'doughnut',
            data: {
                labels: volumeLabels,
                datasets: [{
                    data: volumeValues,
                    backgroundColor: volumeColors,
                    borderWidth: 2,
                    borderColor: '#ffffff',
                    hoverOffset: 10
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            boxWidth: 12,
                            padding: 15,
                            font: { size: 11 }
                        }
                    },
                    tooltip: commonTooltipConfig,
                    title: { display: false }
                },
                layout: {
                    padding: 10
                }
            }
        });

        // --- Chart 2: Trends (Line) ---
        const weeks = ['Oct W1', 'Oct W2', 'Oct W3', 'Oct W4', 'Nov W1', 'Nov W2', 'Nov W3', 'Nov W4', 'Dec W1', 'Dec W2', 'Dec W3', 'Dec W4'];
        
        const ctxLine = document.getElementById('trendLineChart').getContext('2d');
        new Chart(ctxLine, {
            type: 'line',
            data: {
                labels: weeks,
                datasets: [
                    {
                        label: 'Sick Kids',
                        data: [2200, 2300, 2100, 2400, 2500, 2600, 2800, 2900, 3000, 3100, 3200, 2900],
                        borderColor: palette[0], // Blue
                        backgroundColor: palette[0],
                        tension: 0.4,
                        borderWidth: 2,
                        pointRadius: 3
                    },
                    {
                        label: 'Food Banks',
                        data: [1500, 1600, 1800, 1500, 1600, 1900, 2200, 2800, 3500, 4200, 4500, 1300],
                        borderColor: palette[2], // Teal
                        backgroundColor: palette[2],
                        tension: 0.4,
                        borderWidth: 2,
                        pointRadius: 3
                    },
                    {
                        label: 'RMHC',
                        data: [1200, 1250, 1300, 1300, 1400, 1500, 1800, 2100, 2400, 2600, 2800, 1450],
                        borderColor: palette[1], // Orange
                        backgroundColor: palette[1],
                        tension: 0.4,
                        borderWidth: 4, // Thicker line for focus
                        pointRadius: 5,
                        pointBackgroundColor: '#fff',
                        pointBorderWidth: 2
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'top' },
                    tooltip: commonTooltipConfig
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: { color: '#e5e7eb' },
                        title: { display: true, text: 'Weekly Mentions' }
                    },
                    x: {
                        grid: { display: false }
                    }
                }
            }
        });

        // --- Chart 3: Detailed Ranking (Horizontal Bar) ---
        const ctxBar = document.getElementById('rankingBarChart').getContext('2d');
        new Chart(ctxBar, {
            type: 'bar',
            data: {
                labels: volumeLabels, // Wrapped labels
                datasets: [{
                    label: 'Total Mentions Q4 2025',
                    data: volumeValues,
                    backgroundColor: volumeColors,
                    borderRadius: 4,
                    barPercentage: 0.7
                }]
            },
            options: {
                indexAxis: 'y', // Horizontal
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: commonTooltipConfig
                },
                scales: {
                    x: {
                        grid: { color: '#f3f4f6' },
                        beginAtZero: true
                    },
                    y: {
                        grid: { display: false }
                    }
                }
            }
        });

        // --- Chart 4: Sentiment (Stacked Bar) ---
        // Top 5 brands only for clarity
        const top5 = volumeDataRaw.slice(0, 5);
        const top5Labels = top5.map(d => wrapLabel(d.name));
        
        const ctxSentiment = document.getElementById('sentimentChart').getContext('2d');
        new Chart(ctxSentiment, {
            type: 'bar',
            data: {
                labels: top5Labels,
                datasets: [
                    {
                        label: 'Positive',
                        data: [65, 82, 70, 55, 78], // Simulated %
                        backgroundColor: '#10B981', // Green
                    },
                    {
                        label: 'Neutral',
                        data: [30, 15, 25, 35, 20],
                        backgroundColor: '#9CA3AF', // Gray
                    },
                    {
                        label: 'Negative',
                        data: [5, 3, 5, 10, 2],
                        backgroundColor: '#EF4444', // Red
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { stacked: true, grid: { display: false } },
                    y: { stacked: true, max: 100, title: {display: true, text: 'Percentage (%)'} }
                },
                plugins: {
                    tooltip: commonTooltipConfig,
                    legend: { position: 'bottom' }
                }
            }
        });

        // --- Chart 5: Channel Radar ---
        const ctxRadar = document.getElementById('channelRadarChart').getContext('2d');
        new Chart(ctxRadar, {
            type: 'radar',
            data: {
                labels: ['News', 'Blogs', 'Social Media', 'Video', 'Forums'],
                datasets: [
                    {
                        label: 'RMHC',
                        data: [20, 30, 85, 40, 25],
                        fill: true,
                        backgroundColor: 'rgba(249, 115, 22, 0.2)', // Orange transparent
                        borderColor: palette[1],
                        pointBackgroundColor: palette[1],
                        pointBorderColor: '#fff',
                        pointHoverBackgroundColor: '#fff',
                        pointHoverBorderColor: palette[1]
                    },
                    {
                        label: 'Industry Avg',
                        data: [45, 25, 60, 30, 20],
                        fill: true,
                        backgroundColor: 'rgba(156, 163, 175, 0.2)', // Gray transparent
                        borderColor: '#9CA3AF',
                        pointBackgroundColor: '#9CA3AF',
                        pointBorderColor: '#fff',
                        pointHoverBackgroundColor: '#fff',
                        pointHoverBorderColor: '#9CA3AF',
                        borderDash: [5, 5]
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                elements: {
                    line: { borderWidth: 2 }
                },
                scales: {
                    r: {
                        angleLines: { color: '#e5e7eb' },
                        grid: { color: '#e5e7eb' },
                        pointLabels: {
                            font: { size: 11, weight: 'bold' }
                        },
                        suggestedMin: 0,
                        suggestedMax: 100
                    }
                },
                plugins: {
                    tooltip: commonTooltipConfig,
                    legend: { position: 'bottom' }
                }
            }
        });

    </script>
</body>
</html>