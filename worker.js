export default {
  async fetch(request, env) {
    const u = new URL(request.url), t0 = Date.now();
    const J = (o, s = 200) => new Response(JSON.stringify(o, null, 1), {status: s, headers: {"content-type": "application/json; charset=utf-8"}});
    try {
      if (u.pathname === "/health") return J({ok: true, bindings: Object.keys(env)});
      if (u.pathname === "/kb") { const p = env.BRAIN_KB ? await env.BRAIN_KB.get("pack", "json") : null; return J({entries: p ? (p.entries || []).length : 0}); }
      if (u.pathname === "/ask") {
        let q = u.searchParams.get("q") || "";
        if (!q && request.method === "POST") { const b = await request.json().catch(() => ({})); q = b.q || b.question || ""; }
        q = (q || "").trim();
        if (!q) return J({error: "q required"}, 400);
        if (!env.AI) return J({error: "no AI binding", bindings: Object.keys(env)}, 500);
        const ai = await env.AI.run("@cf/meta/llama-3.1-8b-instruct-fp8-fast", {messages: [{role: "system", content: "انت مساعد عربي دقيق وموجز. اجب بالعربية في سطرين على الأكثر. لو السؤال عن معلومة شخصية او بيانات داخلية مش عندك، قول انك مش عارف."}, {role: "user", content: q}], max_tokens: 250});
        return J({question: q, answer: (ai.response || "").trim(), source: "workers-ai", model: "llama-3.1-8b-fp8", ms: Date.now() - t0});
      }
      return new Response("<h1>Elkhayt brain probe</h1><p>try /ask?q=...</p>", {headers: {"content-type": "text/html; charset=utf-8"}});
    } catch (e) {
      return J({error: String((e && e.message) || e), bindings: Object.keys(env), ms: Date.now() - t0}, 500);
    }
  }
};
