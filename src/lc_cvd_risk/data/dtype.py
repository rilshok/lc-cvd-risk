"""Value types of the data models."""

from __future__ import annotations

from enum import StrEnum


class Gender(StrEnum):
    """Gender of a patient."""

    MALE = "male"
    FEMALE = "female"


class Residence(StrEnum):
    """Type of the settlement a person lives in."""

    CITY = "city"
    VILLAGE = "village"


class Presence(StrEnum):
    """Whether a finding is present."""

    YES = "yes"
    NO = "no"


class AorticExpansion(StrEnum):
    """Expansion grade of an aortic segment, `unknown` if it is not measured."""

    UNKNOWN = "unknown"
    NORMAL = "normal"
    DILATION = "dilation"
    ANEURYSM = "aneurysm"

    @classmethod
    def from_diameter(
        cls,
        diameter_mm: float,
        dilation_mm: float,
        aneurysm_mm: float,
    ) -> AorticExpansion:
        """Grade a segment: dilation from `dilation_mm`, aneurysm over `aneurysm_mm`."""
        if diameter_mm > aneurysm_mm:
            return cls.ANEURYSM
        if diameter_mm >= dilation_mm:
            return cls.DILATION
        return cls.NORMAL


class CACDRS(StrEnum):
    """Coronary artery calcium category of the CAC-DRS scale."""

    A0 = "A0"
    A1 = "A1"
    A2 = "A2"
    A3 = "A3"

    @classmethod
    def from_agatston(cls, score: float) -> CACDRS:
        """Categorize an Agatston `score`: A0 is 0, A1 below 100, A2 below 300."""
        if score <= 0:
            return cls.A0
        if score < 100:
            return cls.A1
        if score < 300:
            return cls.A2
        return cls.A3


class ICD10(StrEnum):
    """Disease code of the ICD-10 classification, written without the dot."""

    UNKNOWN = "unknown"
    C3300 = "C3300"
    C339 = "C339"
    C340 = "C340"
    C3401 = "C3401"
    C341 = "C341"
    C3411 = "C3411"
    C3412 = "C3412"
    C342 = "C342"
    C3421 = "C3421"
    C3422 = "C3422"
    C343 = "C343"
    C3431 = "C3431"
    C3432 = "C3432"
    C348 = "C348"
    C3481 = "C3481"
    C3482 = "C3482"
    C349 = "C349"
    C502 = "C502"
    C504 = "C504"
    C509 = "C509"
    C5600 = "C5600"
    C621 = "C621"
    C740 = "C740"
    E117 = "E117"
    G373 = "G373"
    G934 = "G934"
    I212 = "I212"
    I220 = "I220"
    I228 = "I228"
    I248 = "I248"
    I251 = "I251"
    I255 = "I255"
    I258 = "I258"
    I269 = "I269"
    I339 = "I339"
    I420 = "I420"
    I631 = "I631"
    I633 = "I633"
    I635 = "I635"
    I638 = "I638"
    I672 = "I672"
    I678 = "I678"
    I692 = "I692"
    I694 = "I694"
    I702 = "I702"
    I713 = "I713"
    I714 = "I714"
    I801 = "I801"
    J129 = "J129"
    J181 = "J181"
    J188 = "J188"
    J440 = "J440"
    J448 = "J448"
    J449 = "J449"
    J860 = "J860"
    J96 = "J96"
    K255 = "K255"
    K265 = "K265"
    K550 = "K550"
    K701 = "K701"
    K746 = "K746"
    N10 = "N10"
    R99 = "R99"
    T71 = "T71"
    U071 = "U071"
    U072 = "U072"

    @property
    def description(self) -> str:
        """Disease name of the code."""
        return _ICD10_DESCRIPTIONS[self]

    @property
    def is_cardiovascular(self) -> bool:
        """Whether the code is a disease of the circulatory system, I00-I99."""
        return self.startswith("I")


_ICD10_DESCRIPTIONS: dict[ICD10, str] = {
    ICD10.UNKNOWN: "Unknown disease",
    ICD10.C3300: "Malignant neoplasm of trachea",
    ICD10.C339: "Malignant neoplasm of trachea",
    ICD10.C340: "Malignant neoplasm of main bronchus",
    ICD10.C3401: "Malignant neoplasm of right main bronchus",
    ICD10.C341: "Malignant neoplasm of upper lobe, bronchus or lung",
    ICD10.C3411: "Malignant neoplasm of upper lobe, right bronchus or lung",
    ICD10.C3412: "Malignant neoplasm of upper lobe, left bronchus or lung",
    ICD10.C3422: "Malignant neoplasm of middle lobe, left bronchus or lung",
    ICD10.C342: "Malignant neoplasm of middle lobe, bronchus or lung",
    ICD10.C3421: "Malignant neoplasm of middle lobe, right bronchus or lung",
    ICD10.C343: "Malignant neoplasm of lower lobe, bronchus or lung",
    ICD10.C3431: "Malignant neoplasm of lower lobe, right bronchus or lung",
    ICD10.C3432: "Malignant neoplasm of lower lobe, left bronchus or lung",
    ICD10.C348: "Malignant neoplasm of overlapping sites of bronchus and lung",
    ICD10.C3481: "Malignant neoplasm of overlapping sites of right bronchus and lung",
    ICD10.C3482: "Malignant neoplasm of overlapping sites of left bronchus and lung",
    ICD10.C349: "Malignant neoplasm of bronchus or lung, unspecified",
    ICD10.C502: "Malignant neoplasm of upper-inner quadrant of breast",
    ICD10.C504: "Malignant neoplasm of upper-outer quadrant of breast",
    ICD10.C509: "Malignant neoplasm of breast, unspecified",
    ICD10.C5600: "Malignant neoplasm of ovary",
    ICD10.C621: "Malignant neoplasm of descended testis",
    ICD10.C740: "Malignant neoplasm of cortex of adrenal gland",
    ICD10.E117: "Type 2 diabetes mellitus with multiple complications",
    ICD10.G373: (
        "Acute transverse myelitis in demyelinating disease of central nervous system"
    ),
    ICD10.G934: "Encephalopathy, unspecified",
    ICD10.I212: "Acute transmural myocardial infarction of other sites",
    ICD10.I220: "Subsequent myocardial infarction of anterior wall",
    ICD10.I228: "Subsequent myocardial infarction of other sites",
    ICD10.I248: "Other forms of acute ischaemic heart disease",
    ICD10.I251: "Atherosclerotic heart disease",
    ICD10.I255: "Ischaemic cardiomyopathy",
    ICD10.I258: "Other forms of chronic ischaemic heart disease",
    ICD10.I269: "Pulmonary embolism without mention of acute cor pulmonale",
    ICD10.I339: "Acute endocarditis, unspecified",
    ICD10.I420: "Dilated cardiomyopathy",
    ICD10.I631: "Cerebral infarction due to embolism of precerebral arteries",
    ICD10.I633: "Cerebral infarction due to thrombosis of cerebral arteries",
    ICD10.I635: (
        "Cerebral infarction due to unspecified occlusion or stenosis "
        "of cerebral arteries"
    ),
    ICD10.I638: "Other cerebral infarction",
    ICD10.I672: "Cerebral atherosclerosis",
    ICD10.I678: "Other specified cerebrovascular diseases",
    ICD10.I692: "Sequelae of other nontraumatic intracranial haemorrhage",
    ICD10.I694: "Sequelae of stroke, not specified as haemorrhage or infarction",
    ICD10.I702: "Atherosclerosis of arteries of extremities",
    ICD10.I713: "Abdominal aortic aneurysm, ruptured",
    ICD10.I714: "Abdominal aortic aneurysm, without mention of rupture",
    ICD10.I801: "Phlebitis and thrombophlebitis of femoral vein",
    ICD10.J129: "Viral pneumonia, unspecified",
    ICD10.J181: "Lobar pneumonia, unspecified",
    ICD10.J188: "Other pneumonia, organism unspecified",
    ICD10.J440: (
        "Chronic obstructive pulmonary disease with acute lower respiratory infection"
    ),
    ICD10.J448: "Other specified chronic obstructive pulmonary disease",
    ICD10.J449: "Chronic obstructive pulmonary disease, unspecified",
    ICD10.J860: "Pyothorax with fistula",
    ICD10.J96: "Respiratory failure, not elsewhere classified",
    ICD10.K255: "Gastric ulcer, chronic or unspecified with perforation",
    ICD10.K265: "Duodenal ulcer, chronic or unspecified with perforation",
    ICD10.K550: "Acute vascular disorders of intestine",
    ICD10.K701: "Alcoholic hepatitis",
    ICD10.K746: "Other and unspecified cirrhosis of liver",
    ICD10.N10: "Acute tubulo-interstitial nephritis",
    ICD10.R99: "Other ill-defined and unspecified causes of mortality",
    ICD10.T71: "Asphyxiation",
    ICD10.U071: "COVID-19, virus identified",
    ICD10.U072: "COVID-19, virus not identified",
}


class TumorMorphology(StrEnum):
    """Tumor morphology code of the ICD-O-3 classification."""

    UNKNOWN = "unknown"
    M8000_3 = "8000/3"
    M8001_3 = "8001/3"
    M8010_3 = "8010/3"
    M8012_3 = "8012/3"
    M8013_3 = "8013/3"
    M8022_3 = "8022/3"
    M8041_3 = "8041/3"
    M8045_3 = "8045/3"
    M8070_3 = "8070/3"
    M8071_3 = "8071/3"
    M8072_3 = "8072/3"
    M8083_3 = "8083/3"
    M8140_3 = "8140/3"
    M8200_3 = "8200/3"
    M8230_3 = "8230/3"
    M8240_3 = "8240/3"
    M8246_3 = "8246/3"
    M8249_3 = "8249/3"
    M8250_3 = "8250/3"
    M8253_3 = "8253/3"
    M8254_3 = "8254/3"
    M8310_3 = "8310/3"
    M8430_3 = "8430/3"
    M8480_3 = "8480/3"
    M8560_3 = "8560/3"
    M8570_3 = "8570/3"

    @property
    def description(self) -> str:
        """TumorMorphology name of the code."""
        return _TUMOR_MORPHOLOGY_DESCRIPTIONS[self]


_TUMOR_MORPHOLOGY_DESCRIPTIONS: dict[TumorMorphology, str] = {
    TumorMorphology.UNKNOWN: "Unknown morphology",
    TumorMorphology.M8000_3: "Neoplasm, malignant",
    TumorMorphology.M8001_3: "Tumor cells, malignant",
    TumorMorphology.M8010_3: "Carcinoma, NOS",
    TumorMorphology.M8012_3: "Large cell carcinoma, NOS",
    TumorMorphology.M8013_3: "Large cell neuroendocrine carcinoma",
    TumorMorphology.M8022_3: "Pleomorphic carcinoma",
    TumorMorphology.M8041_3: "Small cell carcinoma, NOS",
    TumorMorphology.M8045_3: "Combined small cell carcinoma",
    TumorMorphology.M8070_3: "Squamous cell carcinoma, NOS",
    TumorMorphology.M8071_3: "Squamous cell carcinoma, keratinizing, NOS",
    TumorMorphology.M8072_3: (
        "Squamous cell carcinoma, large cell, nonkeratinizing, NOS"
    ),
    TumorMorphology.M8083_3: "Basaloid squamous cell carcinoma",
    TumorMorphology.M8140_3: "Adenocarcinoma, NOS",
    TumorMorphology.M8200_3: "Adenoid cystic carcinoma",
    TumorMorphology.M8230_3: "Solid carcinoma, NOS",
    TumorMorphology.M8240_3: "Carcinoid tumor, NOS",
    TumorMorphology.M8246_3: "Neuroendocrine carcinoma, NOS",
    TumorMorphology.M8249_3: "Atypical carcinoid tumor",
    TumorMorphology.M8250_3: "Bronchiolo-alveolar adenocarcinoma, NOS",
    TumorMorphology.M8253_3: "Bronchiolo-alveolar carcinoma, mucinous",
    TumorMorphology.M8254_3: (
        "Bronchiolo-alveolar carcinoma, mixed mucinous and non-mucinous"
    ),
    TumorMorphology.M8310_3: "Clear cell adenocarcinoma, NOS",
    TumorMorphology.M8430_3: "Mucoepidermoid carcinoma",
    TumorMorphology.M8480_3: "Mucinous adenocarcinoma",
    TumorMorphology.M8560_3: "Adenosquamous carcinoma",
    TumorMorphology.M8570_3: "Adenocarcinoma with squamous metaplasia",
}


class TumorT(StrEnum):
    """TNM category of the primary tumor."""

    T1 = "T1"
    T2 = "T2"
    T3 = "T3"
    T4 = "T4"
    TX = "TX"


class NodeN(StrEnum):
    """TNM category of the regional lymph nodes."""

    N0 = "N0"
    N1 = "N1"
    N2 = "N2"
    N3 = "N3"
    NX = "NX"


class MetastasisM(StrEnum):
    """TNM category of the distant metastases."""

    M0 = "M0"
    M1 = "M1"
    MX = "MX"


class Stage(StrEnum):
    """Stage of a malignant tumor."""

    UNKNOWN = "unknown"
    I = "I"  # ruff: ignore[ambiguous-variable-name]
    IA = "IA"
    IA2 = "IA2"
    IB = "IB"
    II = "II"
    IIA = "IIA"
    IIB = "IIB"
    III = "III"
    IIIA = "IIIA"
    IIIB = "IIIB"
    IIIC = "IIIC"
    IV = "IV"
    IVA = "IVA"
    IVB = "IVB"
