"""Her analizörün döndürdüğü ortak sonuç tipleri.

Bir analizör metni (ve varsa URL/sayfa verisini) inceler ve şunları raporlar:
  - tetiklenen risk sinyallerinin listesi (Finding), ve
  - veri kaynağının erişilebilir olup olmadığı.

Scanner, analizörler arasındaki Finding.points'i 0-100 güvenilirlik-riski
puanına toplar (yüksek puan = daha az güvenilir).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Finding:
    code: str      # makine-okur sinyal kimliği, örn. "clickbait"
    message: str   # kullanıcıya gösterilen Türkçe gerekçe
    points: int    # risk katkısı (pozitif = güvenilirliği düşürür)


@dataclass
class AnalyzerResult:
    name: str                              # analizör adı, örn. "text_features"
    findings: list[Finding] = field(default_factory=list)
    available: bool = True                 # kaynak başarısızsa False

    @property
    def points(self) -> int:
        return sum(f.points for f in self.findings)
