
const API = "/api";

let charts = {};

const formatNumber = value =>
    Number(value || 0).toLocaleString("en-IN");

const formatCurrency = value =>
    "₹" + Number(value || 0).toLocaleString("en-IN", {
        maximumFractionDigits: 2
    });

const escapeHTML = value =>
    String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);

// FETCH BACKEND DATA
async function getData(endpoint) {
    const response = await fetch(`${API}/${endpoint}`);

    if (!response.ok) {
        throw new Error(`Failed to load ${endpoint}`);
    }

    return response.json();
}

// KPI SUMMARY
async function loadSummary() {
    const data = await getData("summary");

    document.getElementById("totalRevenue").textContent =
        formatCurrency(data.total_revenue);

    document.getElementById("totalUnits").textContent =
        formatNumber(data.total_units_sold);

    document.getElementById("totalProducts").textContent =
        formatNumber(data.total_products);

    document.getElementById("totalCategories").textContent =
        formatNumber(data.total_categories);
}

// CHART FUNCTION
function createChart(id, config) {
    const canvas = document.getElementById(id);

    if (!canvas) return;

    if (charts[id]) {
        charts[id].destroy();
    }

    charts[id] = new Chart(canvas, config);
}

const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            position: "bottom"
        }
    }
};

// MONTHLY REVENUE CHART
async function loadMonthlyRevenue() {
    const data = await getData("monthly-revenue");

    createChart("monthlyChart", {
        type: "line",
        data: {
            labels: data.map(item =>
                `${item.month_name} ${item.year}`
            ),
            datasets: [{
                label: "Monthly Revenue",
                data: data.map(item => item.revenue),
                borderColor: "#2563eb",
                backgroundColor: "rgba(37,99,235,0.15)",
                fill: true,
                tension: 0.4
            }]
        },
        options: commonOptions
    });
}

// CATEGORY REVENUE CHART
async function loadCategoryRevenue() {
    const data = await getData("category-revenue");

    createChart("categoryChart", {
        type: "bar",
        data: {
            labels: data.map(item => item.category),
            datasets: [{
                label: "Revenue",
                data: data.map(item => item.revenue),
                backgroundColor: "#3b82f6",
                borderRadius: 6
            }]
        },
        options: {
            ...commonOptions,
            indexAxis: "y"
        }
    });
}

// SALES CHANNEL CHART
async function loadChannels() {
    const data = await getData("channels");

    createChart("channelChart", {
        type: "doughnut",
        data: {
            labels: data.map(item => item.channel),
            datasets: [{
                data: data.map(item => item.revenue),
                backgroundColor: [
                    "#2563eb",
                    "#16a36a",
                    "#f59e0b",
                    "#8b5cf6"
                ]
            }]
        },
        options: commonOptions
    });
}

// PROMOTION CHART
async function loadPromotions() {
    const data = await getData("promotions");

    createChart("promotionChart", {
        type: "bar",
        data: {
            labels: data.map(item => item.promotion_status),
            datasets: [{
                label: "Average Units Sold",
                data: data.map(item => item.average_units_sold),
                backgroundColor: ["#f59e0b", "#16a36a"],
                borderRadius: 6
            }]
        },
        options: commonOptions
    });
}

// WEEKDAY SALES CHART
async function loadWeekdaySales() {
    const data = await getData("weekday-sales");

    createChart("weekdayChart", {
        type: "bar",
        data: {
            labels: data.map(item => item.day_name),
            datasets: [{
                label: "Revenue",
                data: data.map(item => item.revenue),
                backgroundColor: "#8b5cf6",
                borderRadius: 6
            }]
        },
        options: commonOptions
    });
}

// INVENTORY CHART
async function loadInventory() {
    const data = await getData("inventory");

    createChart("inventoryChart", {
        type: "bar",
        data: {
            labels: data.map(item => item.category),
            datasets: [{
                label: "Average Stock",
                data: data.map(item => item.average_stock),
                backgroundColor: "#16a36a",
                borderRadius: 6
            }]
        },
        options: commonOptions
    });
}

// TOP PRODUCTS TABLE
async function loadProducts() {
    const data = await getData("top-products");

    document.getElementById("productTable").innerHTML =
        data.map((item, index) => `
            <tr>
                <td>${index + 1}</td>
                <td>${escapeHTML(item.sku)}</td>
                <td>${escapeHTML(item.brand)}</td>
                <td>${escapeHTML(item.category)}</td>
                <td>${formatNumber(item.units_sold)}</td>
                <td>${formatCurrency(item.revenue)}</td>
            </tr>
        `).join("");
}

// REGIONAL TABLE
async function loadRegions() {
    const data = await getData("regions");

    document.getElementById("regionTable").innerHTML =
        data.map(item => `
            <tr>
                <td>${escapeHTML(item.region)}</td>
                <td>${formatCurrency(item.revenue)}</td>
                <td>${formatNumber(item.units_sold)}</td>
            </tr>
        `).join("");
}

// SALES RECORDS
async function loadSales() {
    const data = await getData("sales?limit=20");
    renderSales(data);
}

function renderSales(data) {
    const table = document.getElementById("salesTable");

    if (!data.length) {
        table.innerHTML =
            '<tr><td colspan="7">No records found.</td></tr>';
        return;
    }

    table.innerHTML = data.map(item => `
        <tr>
            <td>${escapeHTML(item.date)}</td>
            <td>${escapeHTML(item.sku)}</td>
            <td>${escapeHTML(item.brand)}</td>
            <td>${escapeHTML(item.category)}</td>
            <td>${escapeHTML(item.channel)}</td>
            <td>${formatNumber(item.units_sold)}</td>
            <td>${formatCurrency(item.revenue)}</td>
        </tr>
    `).join("");
}

// PRODUCT SEARCH
async function searchProducts() {
    const keyword =
        document.getElementById("searchInput").value.trim();

    if (!keyword) {
        await loadSales();
        return;
    }

    try {
        const data = await getData(
            `search?q=${encodeURIComponent(keyword)}`
        );

        const table = document.getElementById("salesTable");

        if (!data.length) {
            table.innerHTML =
                '<tr><td colspan="7">No matching records found.</td></tr>';
            return;
        }

        table.innerHTML = data.map(item => `
            <tr>
                <td>${escapeHTML(item.date ?? "—")}</td>
                <td>${escapeHTML(item.sku)}</td>
                <td>${escapeHTML(item.brand)}</td>
                <td>${escapeHTML(item.category)}</td>
                <td>${escapeHTML(item.channel ?? "—")}</td>
                <td>${formatNumber(item.units_sold)}</td>
                <td>${formatCurrency(item.revenue)}</td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Search error:", error);
    }
}

// LOAD COMPLETE DASHBOARD
async function loadDashboard() {

    const functions = [
        loadSummary,
        loadMonthlyRevenue,
        loadCategoryRevenue,
        loadChannels,
        loadPromotions,
        loadWeekdaySales,
        loadInventory,
        loadProducts,
        loadRegions,
        loadSales
    ];

    const results = await Promise.allSettled(
        functions.map(fn => fn())
    );

    results.forEach((result, index) => {
        if (result.status === "rejected") {
            console.error(
                functions[index].name,
                result.reason
            );
        }
    });

    console.log("Dashboard loading completed.");
}

// INITIALIZE
document.addEventListener("DOMContentLoaded", () => {

    if (window.lucide) {
        lucide.createIcons();
    }

    loadDashboard();

    const searchInput = document.getElementById("searchInput");

    if (searchInput) {
        searchInput.addEventListener("keydown", event => {
            if (event.key === "Enter") {
                searchProducts();
            }
        });
    }

});
