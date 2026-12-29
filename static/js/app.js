// 收藏狀態：localStorage 持久化（Issue#2 修復：刷新後保留）；存儲不可用時降級為內存態。
const FAV_KEY = "dsal_favs";
function loadFavs() {
  try {
    const ids = JSON.parse(localStorage.getItem(FAV_KEY));
    return new Set(Array.isArray(ids) ? ids.filter((x) => typeof x === "string") : []);
  } catch (e) {
    return new Set();
  }
}
function saveFavs() {
  try {
    localStorage.setItem(FAV_KEY, JSON.stringify([...favs]));
  } catch (e) {
    // 隱私模式/配額耗盡：本次會話內仍可用（內存態）
  }
}
const favs = loadFavs();
function render() {
  document.querySelectorAll(".fav").forEach((btn) => {
    const on = favs.has(btn.dataset.id);
    if (btn.querySelector("svg")) {
      btn.classList.toggle("text-rose-500", on);
      btn.classList.toggle("text-slate-300", !on);
    } else {
      btn.textContent = on ? "已收藏" : "收藏活動";
      btn.classList.toggle("bg-rose-500", on);
      btn.classList.toggle("bg-indigo-600", !on);
    }
  });
}
document.querySelectorAll(".fav").forEach((btn) => {
  btn.addEventListener("click", () => {
    const id = btn.dataset.id;
    favs.has(id) ? favs.delete(id) : favs.add(id);
    saveFavs();
    render();
  });
});
render();