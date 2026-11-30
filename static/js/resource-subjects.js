(() => {
  const select = document.getElementById("id_materia");
  const script =
    document.currentScript ||
    document.querySelector("script[data-subjects-url]");
  const subjectsUrl = script ? script.dataset.subjectsUrl : "";

  if (!select || !subjectsUrl) return;

  const syncSubjects = async () => {
    try {
      const response = await fetch(subjectsUrl, {
        headers: { Accept: "application/json" },
      });
      if (!response.ok) return;

      const subjects = await response.json();
      if (!Array.isArray(subjects)) return;

      const selectedValue = select.value;
      const existingByName = new Map();

      Array.from(select.options).forEach((option) => {
        if (!option.value) return;
        existingByName.set(option.textContent.trim().toLowerCase(), option);
      });

      subjects.forEach((subject) => {
        const nombre = typeof subject?.nombre === "string" ? subject.nombre.trim() : "";
        if (!nombre) return;
        const key = nombre.toLowerCase();
        if (existingByName.has(key)) return;

        const option = document.createElement("option");
        option.value = nombre;
        option.textContent = nombre;
        select.appendChild(option);
      });

      if (selectedValue) {
        select.value = selectedValue;
      }
    } catch {
      // Django server-rendered options remain available if fetch fails.
    }
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", syncSubjects, { once: true });
  } else {
    syncSubjects();
  }
})();
