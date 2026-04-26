const BASE_URL = "http://127.0.0.1:5000";

console.log("Script Loaded");

// Load KPIs
function loadKPIs() {
    fetch(`${BASE_URL}/api/kpis`)
        .then(res => res.json())
        .then(data => {
            console.log("KPI:", data);

            document.getElementById("sales").innerText =
                data.total_sales.toLocaleString();

            document.getElementById("orders").innerText =
                data.total_orders.toLocaleString();

            document.getElementById("aov").innerText =
                data.avg_order_value.toLocaleString();
        })
        .catch(err => console.error(err));
}

// Sales Trend Chart
function loadSalesChart() {
    fetch(`${BASE_URL}/api/sales_by_month`)
        .then(res => res.json())
        .then(data => {
            const labels = data.map(d => d.order_date);
            const values = data.map(d => d.total_price);

            new Chart(document.getElementById("salesChart"), {
                type: "line",
                data: {
                    labels: labels,
                    datasets: [{
                        label: "Sales",
                        data: values
                    }]
                }
            });
        });
}

// Category Chart
function loadCategoryChart() {
    fetch(`${BASE_URL}/api/top_categories`)
        .then(res => res.json())
        .then(data => {
            const labels = data.map(d => d.product_category);
            const values = data.map(d => d.total_price);

            new Chart(document.getElementById("categoryChart"), {
                type: "bar",
                data: {
                    labels: labels,
                    datasets: [{
                        label: "Sales",
                        data: values
                    }]
                }
            });
        });
}

// Generate Report
function generateReport() {
    const start = document.getElementById("start").value;
    const end = document.getElementById("end").value;

    if (!start || !end) {
        alert("Please select dates");
        return;
    }

    window.open(`${BASE_URL}/api/generate_report?start=${start}&end=${end}`);
}


// Load everything on page load
window.onload = function () {
    loadKPIs();
    loadSalesChart();
    loadCategoryChart();
};
function loadCategoryFilter() {
    fetch(`${BASE_URL}/api/top_categories`)
        .then(res => res.json())
        .then(data => {
            const select = document.getElementById("categoryFilter");

            data.forEach(item => {
                let option = document.createElement("option");
                option.value = item.product_category;
                option.text = item.product_category;
                select.appendChild(option);
            });
        });
}
function loadGrowth() {
    fetch(`${BASE_URL}/api/monthly_growth`)
        .then(res => res.json())
        .then(data => {
            const latest = data[data.length - 1];
            document.getElementById("growth").innerText =
                latest.total_price.toFixed(2);
        });
}
window.onload = function () {
    loadKPIs();
    loadSalesChart();
    loadCategoryChart();
    loadCategoryFilter();
    loadGrowth();
};