// 靜態展示版設定（與 config.py 同步）
const CONFIG = {
  CATEGORIES: ["程式設計", "數學", "管理", "通識", "設計", "語文", "經濟", "物理", "其他"],
  CONDITIONS: ["全新", "良好", "普通"],
  DEFAULT_CONDITION: "普通",
  FILTER_ALL: "全部",
  UNKNOWN_VALUE: "未知",
  MAX_DESCRIPTION_LENGTH: 200,
  MIN_PRICE: 1,
  MAX_PRICE: 2000,
  STORAGE_KEY: "textbook_exchange_listings_v1",
  NEXT_ID_KEY: "textbook_exchange_next_id_v1",
};

// --- 資料層（localStorage） ---
function loadListings() {
  try {
    const raw = localStorage.getItem(CONFIG.STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveListings(listings) {
  localStorage.setItem(CONFIG.STORAGE_KEY, JSON.stringify(listings));
}

function getNextId() {
  const current = parseInt(localStorage.getItem(CONFIG.NEXT_ID_KEY) || "1", 10);
  const next = Number.isInteger(current) && current > 0 ? current : 1;
  localStorage.setItem(CONFIG.NEXT_ID_KEY, String(next + 1));
  return next;
}

// --- 離線模擬 AI 解讀（對齊 ai_service.py） ---
function fakeAnalyzeListing(description) {
  const text = (description || "").trim();

  let category = CONFIG.UNKNOWN_VALUE;
  for (const cat of CONFIG.CATEGORIES) {
    if (text.includes(cat)) {
      category = cat;
      break;
    }
  }

  if (category === CONFIG.UNKNOWN_VALUE) {
    const keywordMap = [
      ["微積分", "數學"],
      ["線性代數", "數學"],
      ["統計", "數學"],
      ["python", "程式設計"],
      ["java", "程式設計"],
      ["程式", "程式設計"],
      ["行銷", "管理"],
      ["會計", "管理"],
      ["力學", "物理"],
      ["電磁", "物理"],
      ["英文", "語文"],
      ["日文", "語文"],
      ["UI", "設計"],
      ["排版", "設計"],
      ["經濟學", "經濟"],
    ];
    const lower = text.toLowerCase();
    for (const [kw, cat] of keywordMap) {
      if (lower.includes(kw.toLowerCase()) && CONFIG.CATEGORIES.includes(cat)) {
        category = cat;
        break;
      }
    }
  }

  let condition = CONFIG.UNKNOWN_VALUE;
  if (["全新", "未拆", "十成新"].some((w) => text.includes(w))) {
    condition = "全新";
  } else if (["八成新", "九成新", "良好", "很新"].some((w) => text.includes(w))) {
    condition = "良好";
  } else if (["普通", "五成新", "六成新", "七成新", "舊", "筆記"].some((w) => text.includes(w))) {
    condition = "普通";
  }

  const priceMatch = text.match(/(-?\d+(?:\.\d+)?)\s*元/) || text.match(/(-?\d+(?:\.\d+)?)/);
  const price = priceMatch ? priceMatch[1] : "0";

  let title = text
    .replace(/賣\s*-?\d+(?:\.\d+)?\s*元?/g, "")
    .replace(/-?\d+(?:\.\d+)?\s*元?/g, "")
    .replace(/[，,。!！?？].*/, "")
    .trim();
  title = title || CONFIG.UNKNOWN_VALUE;

  return { title, category, condition, price };
}

// --- 應用邏輯層（對齊 service.py） ---
function parseValidPrice(rawPrice) {
  const str = String(rawPrice ?? "").trim();
  if (!/^\d+$/.test(str)) return null;
  const value = Number(str);
  if (value >= CONFIG.MIN_PRICE && value <= CONFIG.MAX_PRICE) return value;
  return null;
}

function createListing(description) {
  const text = (description || "").trim();
  if (!text) return { ok: false, message: "請輸入刊登內容。" };
  if (text.length > CONFIG.MAX_DESCRIPTION_LENGTH) {
    return { ok: false, message: `描述太長，請在 ${CONFIG.MAX_DESCRIPTION_LENGTH} 字以內。` };
  }

  let parsed;
  try {
    parsed = fakeAnalyzeListing(text);
  } catch {
    return { ok: false, message: "AI 暫時無法回應，請稍後再試。" };
  }

  const title = (parsed.title || "").trim();
  if (!title || title === CONFIG.UNKNOWN_VALUE) {
    return { ok: false, message: "請寫出書名。" };
  }

  const category = (parsed.category || "").trim();
  if (!category || category === CONFIG.UNKNOWN_VALUE || !CONFIG.CATEGORIES.includes(category)) {
    return { ok: false, message: "請說明是哪一類的書（例如：程式設計、數學、管理）。" };
  }

  const price = parseValidPrice(parsed.price);
  if (price === null) {
    return { ok: false, message: `請寫出 ${CONFIG.MIN_PRICE} 到 ${CONFIG.MAX_PRICE} 元的價格。` };
  }

  let condition = (parsed.condition || "").trim();
  if (!condition || condition === CONFIG.UNKNOWN_VALUE || !CONFIG.CONDITIONS.includes(condition)) {
    condition = CONFIG.DEFAULT_CONDITION;
  }

  const listings = loadListings();
  const id = getNextId();
  listings.push({ id, description: text, title, category, condition, price, is_sold: false });
  saveListings(listings);

  return {
    ok: true,
    message: `已刊登 ${id} 號：${title}（${category}，${condition}，${price} 元）。請於 7 天內與買家面交。`,
  };
}

function queryListings(selectedCategory) {
  const listings = loadListings().filter((item) => {
    if (item.is_sold) return false;
    if (selectedCategory === CONFIG.FILTER_ALL) return true;
    return item.category === selectedCategory;
  });

  if (listings.length === 0) {
    return { rows: [], message: "目前沒有符合的二手書。" };
  }

  listings.sort((a, b) => a.price - b.price || a.id - b.id);
  return { rows: listings, message: `共找到 ${listings.length} 本符合的二手書。` };
}

function markSold(rawId) {
  const targetId = parseInt(String(rawId ?? "").trim(), 10);
  if (!Number.isInteger(targetId)) {
    return { ok: false, message: `找不到 ${rawId || 0} 號刊登。` };
  }

  const listings = loadListings();
  const record = listings.find((item) => item.id === targetId);
  if (!record) return { ok: false, message: `找不到 ${targetId} 號刊登。` };
  if (record.is_sold) return { ok: false, message: `${targetId} 號已經售出了。` };

  record.is_sold = true;
  saveListings(listings);
  return { ok: true, message: `${targetId} 號已標記為售出。` };
}

// --- 介面層 ---
function showMessage(el, text, type = "info") {
  el.textContent = text;
  el.className = `message show ${type}`;
}

function renderTable(rows) {
  const tbody = document.getElementById("query-tbody");
  tbody.innerHTML = "";
  for (const item of rows) {
    const tr = document.createElement("tr");
    for (const val of [item.id, item.title, item.category, item.condition, item.price, item.description]) {
      const td = document.createElement("td");
      td.textContent = String(val);
      tr.appendChild(td);
    }
    tbody.appendChild(tr);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  // 初始化類別下拉選單
  const categorySelect = document.getElementById("category-select");
  for (const cat of [CONFIG.FILTER_ALL, ...CONFIG.CATEGORIES]) {
    const option = document.createElement("option");
    option.value = cat;
    option.textContent = cat;
    categorySelect.appendChild(option);
  }

  // 分頁切換
  const tabs = document.querySelectorAll(".tab");
  const panels = document.querySelectorAll(".panel");
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.tab;
      tabs.forEach((t) => {
        t.classList.toggle("active", t === tab);
        t.setAttribute("aria-selected", String(t === tab));
      });
      panels.forEach((p) => {
        p.classList.toggle("active", p.id === `tab-${target}`);
      });
      if (target === "query") {
        document.getElementById("query-btn").click();
      }
    });
  });

  // 字數計數
  const descInput = document.getElementById("description-input");
  const charCount = document.getElementById("char-count");
  descInput.addEventListener("input", () => {
    const len = descInput.value.trim().length;
    charCount.textContent = `${len} / ${CONFIG.MAX_DESCRIPTION_LENGTH}`;
    charCount.classList.toggle("over", len > CONFIG.MAX_DESCRIPTION_LENGTH);
  });

  // 刊登
  const createOutput = document.getElementById("create-output");
  document.getElementById("create-btn").addEventListener("click", () => {
    const result = createListing(descInput.value);
    showMessage(createOutput, result.message, result.ok ? "success" : "error");
    if (result.ok) {
      descInput.value = "";
      charCount.textContent = `0 / ${CONFIG.MAX_DESCRIPTION_LENGTH}`;
      charCount.classList.remove("over");
    }
  });

  // 查詢
  const queryMessage = document.getElementById("query-message");
  document.getElementById("query-btn").addEventListener("click", () => {
    const result = queryListings(categorySelect.value);
    renderTable(result.rows);
    showMessage(queryMessage, result.message, result.rows.length ? "info" : "error");
  });

  // 標記已售出
  const soldInput = document.getElementById("sold-id-input");
  const soldOutput = document.getElementById("sold-output");
  document.getElementById("sold-btn").addEventListener("click", () => {
    const result = markSold(soldInput.value);
    showMessage(soldOutput, result.message, result.ok ? "success" : "error");
  });
});
