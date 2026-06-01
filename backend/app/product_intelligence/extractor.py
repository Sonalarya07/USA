import re
from typing import Optional, Dict, Any
import structlog
from .models import ProductSpecifications, CategoryEnum

log = structlog.get_logger()

STORAGE_PATTERNS = [
    re.compile(r'(\d+)\s*(?:GB|TB)\s*(?:SSD|HDD)?', re.IGNORECASE),
    re.compile(r'(?:storage|capacity)[:\s]*(\d+\s*(?:GB|TB))', re.IGNORECASE),
]
RAM_PATTERNS = [
    re.compile(r'(\d+)\s*GB\s*(?:RAM|memory)', re.IGNORECASE),
    re.compile(r'(?:RAM|memory)[:\s]*(\d+\s*GB)', re.IGNORECASE),
]
PROCESSOR_PATTERNS = [
    re.compile(r'(i[3-9]-\d{4,5}[A-Z]?[A-Z]?)', re.IGNORECASE),
    re.compile(r'(Ryzen\s+\d+)\s*(\d+)', re.IGNORECASE),
    re.compile(r'(Snapdragon\s+\d+)', re.IGNORECASE),
    re.compile(r'(A\d{2,3}\s*(?:Bionic|Chip)?)', re.IGNORECASE),
    re.compile(r'(M[1-4]\s*(?:Pro|Max|Ultra)?)', re.IGNORECASE),
    re.compile(r'(MediaTek\s+\w+)', re.IGNORECASE),
    re.compile(r'(Exynos\s+\d+)', re.IGNORECASE),
    re.compile(r'(Tensor\s+\w+)', re.IGNORECASE),
    re.compile(r'(Kirin\s+\d+)', re.IGNORECASE),
    re.compile(r'(Intel\s+(?:Core\s+)?\w+)', re.IGNORECASE),
]
COLOR_PATTERNS = [
    re.compile(r'\b(Black|White|Red|Blue|Green|Yellow|Pink|Purple|Orange|Gold|Silver|Gray|Grey)\b', re.IGNORECASE),
    re.compile(r'\b(Midnight|Starlight|Space\s*(?:Gray|Black)|Product\s*Red|Rose\s*Gold|Titanium)\b', re.IGNORECASE),
]
CONDITION_PATTERNS = [
    (re.compile(r'\b(New|Brand\s*New|Factory\s*New|Sealed)\b', re.IGNORECASE), "New"),
    (re.compile(r'\b(Refurbished|Renewed|Certified\s*Refurbished)\b', re.IGNORECASE), "Refurbished"),
    (re.compile(r'\b(Used|Pre-owned|Preowned|Second\s*Hand)\b', re.IGNORECASE), "Used"),
    (re.compile(r'\b(Open\s*Box)\b', re.IGNORECASE), "Open Box"),
    (re.compile(r'\b(International\s*(?:Version|Model|Edition))\b', re.IGNORECASE), "International Version"),
]
VARIANT_PATTERNS = [
    (re.compile(r'\b(Plus|Pro|Max|Ultra|Mini|Lite|SE|Pro\s*Max|Ultra\s*Max)\b', re.IGNORECASE), None),
    (re.compile(r'\b(\d+)\s*(?:inches?|"|inch)\b', re.IGNORECASE), None),
]
SIZE_PATTERNS = [
    re.compile(r'(\d+)\s*(?:inches?|"|inch)', re.IGNORECASE),
    re.compile(r'(XS|S|M|L|XL|XXL|XXXL)\b', re.IGNORECASE),
]
CAPACITY_PATTERNS = [
    re.compile(r'(\d+(?:\.\d+)?)\s*(?:L|Litres?|kg|KG|Cu\.?\s*Ft\.?)', re.IGNORECASE),
]
POWER_PATTERNS = [
    re.compile(r'(\d+)\s*W(?:atts?)?', re.IGNORECASE),
    re.compile(r'(\d+(?:\.\d+)?)\s*(?:HP|Horsepower)', re.IGNORECASE),
]
GENDER_PATTERNS = [
    (re.compile(r'\b(Men|Women|Unisex|Kids|Boys|Girls)\b', re.IGNORECASE), None),
]
MATERIAL_PATTERNS = [
    re.compile(r'\b(Cotton|Polyester|Leather|Denim|Silk|Wool|Linen|Nylon|Spandex|Rayon)\b', re.IGNORECASE),
]

BRAND_ALIASES = {
    "apple": "Apple", "samsung": "Samsung", "oneplus": "OnePlus", "xiaomi": "Xiaomi",
    "realme": "Realme", "oppo": "OPPO", "vivo": "Vivo", "nokia": "Nokia",
    "google": "Google", "lg": "LG", "sony": "Sony", "dell": "Dell",
    "hp": "HP", "lenovo": "Lenovo", "asus": "ASUS", "acer": "Acer",
    "msi": "MSI", "boAt": "boAt", "noise": "Noise", "fireboltt": "Fire-Boltt",
    "nikon": "Nikon", "canon": "Canon", "bose": "Bose", "jbl": "JBL",
    "puma": "Puma", "nike": "Nike", "adidas": "Adidas", "levi": "Levi's",
    "zara": "Zara", "hm": "H&M", "uniqlo": "Uniqlo",
}
MODEL_PATTERNS = [
    re.compile(r'(iPhone\s*\d{2,3}\s*(?:Plus|Pro\s*Max|Pro|Mini|SE)?)', re.IGNORECASE),
    re.compile(r'(Galaxy\s+\w+\s+\d+[A-Za-z]*)', re.IGNORECASE),
    re.compile(r'(Pixel\s+\d+[a-z]?)', re.IGNORECASE),
    re.compile(r'(OnePlus\s+\d+)', re.IGNORECASE),
    re.compile(r'(Mi\s+\d+[A-Za-z]*)', re.IGNORECASE),
    re.compile(r'(Redmi\s+\w+\d+)', re.IGNORECASE),
    re.compile(r'(Realme\s+\d+\s*(?:Pro|Plus)?)', re.IGNORECASE),
    re.compile(r'(Nothing\s+Phone\s*\d*)', re.IGNORECASE),
    re.compile(r'(MacBook\s*(?:Air|Pro)?)', re.IGNORECASE),
    re.compile(r'(ThinkPad\s+\w+)', re.IGNORECASE),
    re.compile(r'(Inspiron\s+\d+)', re.IGNORECASE),
    re.compile(r'(XPS\s+\d+)', re.IGNORECASE),
    re.compile(r'(Galaxy\s+(?:Tab|Watch|Buddy)?\s*\w*)', re.IGNORECASE),
    re.compile(r'(iPad\s*(?:Pro|Air|Mini)?)', re.IGNORECASE),
    re.compile(r'(Watch\s+(?:Series\s+)?\d+)', re.IGNORECASE),
    re.compile(r'(AirPods\s*(?:Pro|Max)?)', re.IGNORECASE),
]


class ProductSpecificationExtractionService:

    def __init__(self):
        self.brand_patterns = {
            name: re.compile(r'\b' + re.escape(name) + r'\b', re.IGNORECASE)
            for name in BRAND_ALIASES
        }

    async def extract(self, title: str, description: Optional[str] = None, category: Optional[str] = None) -> ProductSpecifications:
        combined = title
        if description:
            combined += " " + description

        category = self._detect_category(title, category)

        specs = ProductSpecifications(
            raw_title=title,
            category=category,
        )

        specs.brand = self._extract_brand(combined)
        specs.model = self._extract_model(combined, specs.brand)

        if category in ("electronics", "general"):
            specs.storage = self._extract_storage(combined)
            specs.ram = self._extract_ram(combined)
            specs.processor = self._extract_processor(combined)

        specs.color = self._extract_color(combined)
        specs.condition = self._extract_condition(combined)

        if category == "fashion":
            specs.size = self._extract_size(combined)
            specs.gender = self._extract_gender(combined)
            specs.material = self._extract_material(combined)

        if category == "appliances":
            specs.capacity = self._extract_capacity(combined)
            specs.power = self._extract_power(combined)

        specs.variant = self._extract_variant(combined)
        specs.confidence = self._calculate_confidence(specs)

        return specs

    def _detect_category(self, title: str, hint: Optional[str] = None) -> str:
        if hint and hint in ("electronics", "fashion", "appliances"):
            return hint

        electronics_keywords = ["phone", "laptop", "tablet", "smartphone", "camera", "tv", "television",
                                "headphone", "earphone", "speaker", "smartwatch", "watch", "charger",
                                "iPhone", "iPad", "MacBook", "Galaxy", "Pixel", "gaming", "console"]
        fashion_keywords = ["shirt", "jeans", "dress", "shoe", "sneaker", "jacket", "trouser",
                            "t-shirt", "skirt", "sweater", "hoodie", "short", "sock", "belt",
                            "hat", "cap", "watch", "sunglass", "bag", "wallet"]
        appliances_keywords = ["fridge", "refrigerator", "washing", "machine", "microwave", "oven",
                               "ac", "air conditioner", "cooler", "heater", "fan", "mixer",
                               "grinder", "toaster", "vacuum", "cleaner", "iron", "kettle"]

        title_lower = title.lower()
        for kw in electronics_keywords:
            if kw.lower() in title_lower:
                return "electronics"
        for kw in fashion_keywords:
            if kw.lower() in title_lower:
                return "fashion"
        for kw in appliances_keywords:
            if kw.lower() in title_lower:
                return "appliances"

        return "general"

    def _extract_brand(self, text: str) -> Optional[str]:
        for name, pattern in self.brand_patterns.items():
            if pattern.search(text):
                return BRAND_ALIASES[name]
        return None

    def _extract_model(self, text: str, brand: Optional[str] = None) -> Optional[str]:
        for pattern in MODEL_PATTERNS:
            match = pattern.search(text)
            if match:
                model = match.group(1)
                if brand:
                    model = model.replace(brand, "").strip()
                return model.strip() if model else None
        return None

    def _extract_storage(self, text: str) -> Optional[str]:
        for pattern in STORAGE_PATTERNS:
            match = pattern.search(text)
            if match:
                val = match.group(1).upper()
                if not val.endswith("TB"):
                    val += "GB" if val.isdigit() else ""
                return val
        return None

    def _extract_ram(self, text: str) -> Optional[str]:
        for pattern in RAM_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1).upper()
        return None

    def _extract_processor(self, text: str) -> Optional[str]:
        for pattern in PROCESSOR_PATTERNS:
            match = pattern.search(text)
            if match:
                processor = match.group(0)
                return processor.strip()
        return None

    def _extract_color(self, text: str) -> Optional[str]:
        for pattern in COLOR_PATTERNS:
            match = pattern.search(text)
            if match:
                color = match.group(1)
                return color.capitalize() if color.islower() else color
        return None

    def _extract_condition(self, text: str) -> str:
        for pattern, condition in CONDITION_PATTERNS:
            if pattern.search(text):
                return condition
        return "New"

    def _extract_variant(self, text: str) -> Optional[str]:
        for pattern, _ in VARIANT_PATTERNS:
            match = pattern.search(text)
            if match:
                variant = match.group(1)
                return variant.strip()
        return None

    def _extract_size(self, text: str) -> Optional[str]:
        for pattern in SIZE_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1)
        return None

    def _extract_gender(self, text: str) -> Optional[str]:
        for pattern, _ in GENDER_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1).capitalize()
        return None

    def _extract_material(self, text: str) -> Optional[str]:
        for pattern in MATERIAL_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(1).capitalize()
        return None

    def _extract_capacity(self, text: str) -> Optional[str]:
        for pattern in CAPACITY_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(0)
        return None

    def _extract_power(self, text: str) -> Optional[str]:
        for pattern in POWER_PATTERNS:
            match = pattern.search(text)
            if match:
                return match.group(0)
        return None

    def _calculate_confidence(self, specs: ProductSpecifications) -> float:
        score = 0.0
        if specs.brand:
            score += 25.0
        if specs.model:
            score += 25.0
        if specs.storage or specs.ram or specs.processor:
            score += 20.0
        if specs.color:
            score += 15.0
        if specs.condition != "Unknown":
            score += 10.0
        if specs.variant:
            score += 5.0
        return min(score, 100.0)

    def extract_sync(self, title: str, description: Optional[str] = None, category: Optional[str] = None) -> ProductSpecifications:
        import asyncio
        return asyncio.run(self.extract(title, description, category))


extraction_service = ProductSpecificationExtractionService()
