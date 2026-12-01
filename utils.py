def format_sources(sources):
    unique=[]
    for s in sources:
        label=f"- **{s.get('filename','Unknown')}**, page {s.get('page','?')}"
        if label not in unique:unique.append(label)
    return "\n".join(unique) if unique else "No sources available."
