
document.addEventListener("DOMContentLoaded", () => {
  console.log("Blog website loaded");
});
window.addEventListener("scroll", function () {
  const nav = document.querySelector(".custom-navbar");
  if (window.scrollY > 50) {
    nav.classList.add("shrink");
  } else {
    nav.classList.remove("shrink");
  }
});