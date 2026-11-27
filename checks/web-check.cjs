const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");

(async function verify() {
    const root = path.resolve(__dirname, "..");
    const evidence = path.resolve(process.argv[3] || path.join(root, "web-test-output"));
    fs.mkdirSync(evidence, { recursive: true });
    const browser = await chromium.launch({executablePath:process.env.LEDGER_CHROME || undefined, headless:true});
    try {
        const page = await browser.newPage({viewport:{width:1280,height:770},deviceScaleFactor:1,locale:"ko-KR",acceptDownloads:true});
        const problems = [];
        page.on("pageerror", error => problems.push(error.message));
        await page.goto(process.argv[2] || "http://127.0.0.1:8765");
        const rows = [];
        const check = (action, expected, actual) => {
            assert.deepEqual(actual, expected, action);
            rows.push({action, expected, actual});
        };
        const id = name => page.locator("#"+name);
        await id("sample").click();
        await id("filename").getByText("finance.csv").waitFor();
        await id("analyze").click();
        await id("save").waitFor({state:"visible"});
        await page.waitForFunction(() => !document.querySelector("#save").disabled);
        check("회계팀 예시 불러오기 → 검사",["43,600원","10,900원","4건",4],
              [await id("total").innerText(),await id("average").innerText(),await id("count").innerText(),await page.locator("#items tr").count()]);
        await page.screenshot({path:path.join(evidence,"app-result.png")});
        const downloadEvent = page.waitForEvent("download");
        await id("save").click();
        await (await downloadEvent).saveAs(path.join(evidence,"report.json"));
        const saved = JSON.parse(fs.readFileSync(path.join(evidence,"report.json"),"utf8"));
        check("다운로드한 JSON의 합계와 쉼표가 있는 항목", [43600,"색지, 테이프"],[saved.total_won,saved.items[3].item]);
        await id("category").fill("인쇄비");
        check("필터 변경 직후 옛 결과 저장 방지",true,await id("save").isDisabled());
        await id("analyze").click();
        await page.waitForFunction(() => document.querySelector("#total").textContent === "18,400원");
        check("인쇄비 필터",[2,"9,200원"],[await page.locator("#items tr").count(),await id("average").innerText()]);
        await id("file").setInputFiles(path.join(root,"examples","invalid.csv"));
        await id("analyze").click();
        await page.waitForSelector(".message.error");
        check("사용자 파일의 필터 밖 오류와 저장 차단",["3행: 금액은 0~999999999 사이의 정수여야 합니다.",true,0],
              [await id("status").innerText(),await id("save").isDisabled(),await page.locator("#items tr").count()]);
        await id("file").setInputFiles(path.join(root,"examples","club.csv"));
        await id("category").fill("배송비");
        await id("analyze").click();
        await page.waitForFunction(() => document.querySelector("#count").textContent === "0건");
        check("파일 교체 후 빈 필터 결과",["0원","조건에 맞는 지출이 없습니다."],
              [await id("total").innerText(),await id("empty").innerText()]);
        await page.setViewportSize({width:390,height:844});
        check("390px 화면 가로 넘침",false,await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth));
        check("브라우저 실행 오류",[],problems);
        fs.writeFileSync(path.join(evidence,"web-check.json"),JSON.stringify({browser:browser.version(),checks:rows.length,records:rows},null,2)+"\n");
        console.log(JSON.stringify(rows));
    } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
