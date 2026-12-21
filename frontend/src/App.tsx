import { useEffect, useState } from "react";

type Health = { status: string; ollama_available: boolean; model: string };

export default function App() {
  const [title, setTitle] = useState("Новый документ");
  const [prompt, setPrompt] = useState("");
  const [style, setStyle] = useState("Деловой");
  const [health, setHealth] = useState<Health | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetch("/api/health").then((r) => r.json()).then(setHealth).catch(() => setHealth(null));
  }, []);

  async function createDocument() {
    if (prompt.trim().length < 10) { setMessage("Опиши документ подробнее — минимум 10 символов."); return; }
    setBusy(true);
    setMessage("ИИ готовит структуру и собирает файл Word…");
    try {
      const response = await fetch("/api/documents/docx", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, prompt, style, language: "Русский" })
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || "Не удалось создать документ.");
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = (title.trim() || "document").replace(/[\\\\/:*?\"<>|]/g, "_") + ".docx";
      anchor.click();
      URL.revokeObjectURL(url);
      setMessage("Документ создан и загружен.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Произошла неизвестная ошибка.");
    } finally { setBusy(false); }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-mark">A</span> AI Office</a>
        <div className="local-status"><i className={health?.ollama_available ? "online" : "offline"} />{health?.ollama_available ? `Локальная модель: ${health.model}` : "Ollama не подключена"}</div>
      </header>
      <section className="hero">
        <div className="eyebrow">ВАША ЛОКАЛЬНАЯ ДОКУМЕНТ-СТУДИЯ</div>
        <h1>Документы.<br /><span>Без рутины.</span></h1>
        <p>Опишите задачу — AI Office подготовит содержимое и создаст настоящий файл Word на вашем компьютере.</p>
      </section>
      <section className="workspace">
        <div className="section-heading"><div><span className="step">01</span><h2>Создать документ</h2></div><span className="format">DOCX · WORD</span></div>
        <label htmlFor="title">Название документа</label>
        <input id="title" value={title} onChange={(e) => setTitle(e.target.value)} maxLength={160} />
        <label htmlFor="prompt">Что нужно подготовить?</label>
        <textarea id="prompt" value={prompt} onChange={(e) => setPrompt(e.target.value)} placeholder="Например: подготовь подробный доклад о компьютерных сетях. Объясни назначение, основные типы, оборудование, протоколы и приведи практические примеры…" rows={7} maxLength={12000} />
        <div className="form-bottom">
          <div className="style-control"><label htmlFor="style">Стиль документа</label><select id="style" value={style} onChange={(e) => setStyle(e.target.value)}><option>Деловой</option><option>Учебный</option><option>Научно-популярный</option><option>Краткий и структурированный</option></select></div>
          <button onClick={createDocument} disabled={busy || !health?.ollama_available}>{busy ? "Создаём…" : "Создать DOCX"} <span>↗</span></button>
        </div>
        {message && <div className="message" role="status">{message}</div>}
        {!health?.ollama_available && <div className="notice">Для генерации запустите Ollama и установите модель: <code>ollama pull qwen3:4b</code>. Приложение не отправляет запросы во внешний облачный ИИ.</div>}
      </section>
      <footer><span>AI OFFICE <b>0.1.0</b></span><span>Локальная обработка · Ваши файлы остаются у вас</span></footer>
    </main>
  );
}
