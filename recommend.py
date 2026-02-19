from memory import detect_emotion

KAREN_CAPABILITIES = {
    "tarefas": "Adicionar, listar e completar tarefas",
    "fatos": "Aprender e lembrar fatos importantes sobre você",
    "resumo": "Fazer resumo diário das suas conversas, tarefas e emoções",
    "estatísticas": "Gerar estatísticas pessoais sobre tarefas e emoções",
    "emoções": "Detectar emoções nas suas mensagens"
}

async def recommend_capabilities(user_text: str):
    user_lower = user_text.lower()
    recommendations = []

    if any(w in user_lower for w in ["tarefa", "fazer", "organizar"]):
        recommendations.append("Posso ajudá-lo a gerenciar suas tarefas.")
    if any(w in user_lower for w in ["não sei", "o que fazer", "ideia"]):
        recommendations.append("Quer que eu sugira algo ou mostre suas tarefas e lembretes?")
    if any(w in user_lower for w in ["minha", "é", "lembra"]):
        recommendations.append("Posso lembrar fatos importantes sobre você.")
    if any(w in user_lower for w in ["estatística", "resumo", "hoje"]):
        recommendations.append("Posso gerar resumo diário ou estatísticas pessoais.")

    if not recommendations:
        emo = detect_emotion(user_text)
        if emo == "negativo":
            recommendations.append("Quer que eu sugira atividades para melhorar o seu humor?")
        elif emo == "neutro":
            recommendations.append("Posso ajudá-lo a organizar tarefas ou criar lembretes.")
        elif emo == "positivo":
            recommendations.append("Quer adicionar algo novo às suas tarefas ou fatos que devo lembrar?")

    return recommendations
