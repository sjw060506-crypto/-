"use strict";
const byId = (id) => document.getElementById(id);
const won = (amount) => amount.toLocaleString("ko-KR") + "원";
let selected = null;
let savedJson = null;
let revision = 0;

function resetResults() {
    revision++;
    savedJson = null;
    byId("save").disabled = true;
    byId("analyze").disabled = !selected;
    for (const id of ["total", "average", "count"]) byId(id).textContent = "—";
    byId("items").replaceChildren();
    byId("scope").textContent = "";
    byId("empty").hidden = false;
    byId("empty").textContent = "CSV를 정산하면 지출 내역이 표시됩니다.";
    byId("status").className = "message";
    byId("status").textContent = "";
}

function choose(file) {
    selected = file;
    byId("filename").textContent = file ? file.name : "선택한 파일 없음";
    resetResults();
}

byId("file").addEventListener("change", (event) => choose(event.target.files[0]));
byId("category").addEventListener("input", resetResults);
byId("sample").onclick = async () => {
    const version = ++revision;
    try {
        const response = await fetch("/example.csv");
        if (!response.ok) throw new Error("예시 파일을 열 수 없습니다.");
        const file = new File([await response.blob()], "finance.csv");
        if (version !== revision) return;
        byId("file").value = "";
        choose(file);
    } catch (error) {
        if (version === revision) byId("status").textContent = error.message;
    }
};

byId("analyze").onclick = async () => {
    resetResults();
    const version = revision;
    byId("analyze").disabled = true;
    byId("status").textContent = "장부를 검사하는 중입니다.";
    try {
        if (selected.size > 2 * 1024 * 1024) throw new Error("2 MiB 이하의 CSV를 선택하세요.");
        const response = await fetch("/analyze?category=" + encodeURIComponent(byId("category").value), {
            method: "POST", headers: {"Content-Type": "application/octet-stream"}, body: selected
        });
        const body = await response.text();
        if (version !== revision) return;
        if (!response.ok) throw new Error(body);
        const result = JSON.parse(body);
        byId("total").textContent = won(result.total_won);
        byId("average").textContent = won(result.average_won);
        byId("count").textContent = result.count + "건";
        byId("scope").textContent = result.filter || "전체 분류";
        const rows = document.createDocumentFragment();
        for (const item of result.items) {
            const tr = document.createElement("tr");
            for (const value of [item.item, item.category, won(item.amount_won)]) {
                const td = document.createElement("td");
                td.textContent = value;
                tr.append(td);
            }
            rows.append(tr);
        }
        byId("items").replaceChildren(rows);
        byId("empty").hidden = result.count > 0;
        byId("empty").textContent = "조건에 맞는 지출이 없습니다.";
        byId("status").textContent = "검사를 마쳤습니다.";
        savedJson = body;
        byId("save").disabled = false;
    } catch (error) {
        if (version !== revision) return;
        byId("status").textContent = error.message;
        byId("status").className = "message error";
    } finally {
        if (version === revision) byId("analyze").disabled = !selected;
    }
};

byId("save").onclick = () => {
    if (savedJson === null) return;
    const url = URL.createObjectURL(new Blob([savedJson], {type:"application/json"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = "report.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
};
