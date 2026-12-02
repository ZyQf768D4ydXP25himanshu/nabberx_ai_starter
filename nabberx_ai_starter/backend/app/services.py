import re
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import SoftwareProduct

def tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9+#.-]+", (text or "").lower()))

def find_products(db: Session, category: str = "", query: str = "", limit: int = 8):
    products = db.scalars(select(SoftwareProduct)).all()
    q = tokens(query)
    ranked = []
    for p in products:
        score = 0
        if category and p.category.lower() == category.lower():
            score += 5
        fields = " ".join([p.name, p.vendor, p.category, p.description] + p.features + p.industries + p.integrations)
        score += len(q.intersection(tokens(fields))) * 2
        if score > 0:
            ranked.append((score, p))
    ranked.sort(key=lambda x: (-x[0], x[1].name))
    return [p for _, p in ranked[:limit]]

def product_dict(p: SoftwareProduct) -> dict:
    return {
        "id": p.id, "name": p.name, "vendor": p.vendor, "category": p.category,
        "description": p.description, "features": p.features, "deployment": p.deployment,
        "industries": p.industries, "integrations": p.integrations,
        "pricing_model": p.pricing_model, "limitations": p.limitations,
        "source_url": p.source_url, "verified_at": p.verified_at
    }

def rank_for_advisor(db: Session, data: dict):
    terms = " ".join([data["industry"], data["description"], " ".join(data["requirements"])])
    products = find_products(db, query=terms, limit=10)
    scored = []
    requirements = tokens(" ".join(data["requirements"]) + " " + data["description"])
    industry = data["industry"].lower()
    for p in products:
        feature_terms = tokens(" ".join(p.features) + " " + p.description)
        matched = sorted(requirements.intersection(feature_terms))
        score = min(100, 30 + len(matched) * 12 + (15 if industry in " ".join(p.industries).lower() else 0))
        scored.append({"product": product_dict(p), "preliminary_match_score": score,
                       "matched_terms": matched})
    scored.sort(key=lambda x: x["preliminary_match_score"], reverse=True)
    return scored[:5]
