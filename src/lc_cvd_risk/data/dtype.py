"""Value types of the data models."""

from __future__ import annotations

from enum import StrEnum


class Gender(StrEnum):
    """Gender of a patient."""

    MALE = "male"
    FEMALE = "female"


class Presence(StrEnum):
    """Whether a finding is present."""

    YES = "yes"
    NO = "no"


class AorticExpansion(StrEnum):
    """Expansion grade of an aortic segment."""

    NONE = "none"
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
        return cls.NONE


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
    C340 = "C340"
    C3401 = "C3401"
    C341 = "C341"
    C3411 = "C3411"
    C3412 = "C3412"
    C342 = "C342"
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
    C621 = "C621"
    C740 = "C740"
    E117 = "E117"
    G373 = "G373"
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
    J448 = "J448"
    J449 = "J449"
    J860 = "J860"
    J96 = "J96"
    K550 = "K550"
    K701 = "K701"
    K746 = "K746"
    N10 = "N10"
    R99 = "R99"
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
    ICD10.C340: "Malignant neoplasm of main bronchus",
    ICD10.C3401: "Malignant neoplasm of right main bronchus",
    ICD10.C341: "Malignant neoplasm of upper lobe, bronchus or lung",
    ICD10.C3411: "Malignant neoplasm of upper lobe, right bronchus or lung",
    ICD10.C3412: "Malignant neoplasm of upper lobe, left bronchus or lung",
    ICD10.C342: "Malignant neoplasm of middle lobe, bronchus or lung",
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
    ICD10.C621: "Malignant neoplasm of descended testis",
    ICD10.C740: "Malignant neoplasm of cortex of adrenal gland",
    ICD10.E117: "Type 2 diabetes mellitus with multiple complications",
    ICD10.G373: (
        "Acute transverse myelitis in demyelinating disease of central nervous system"
    ),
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
    ICD10.J448: "Other specified chronic obstructive pulmonary disease",
    ICD10.J449: "Chronic obstructive pulmonary disease, unspecified",
    ICD10.J860: "Pyothorax with fistula",
    ICD10.J96: "Respiratory failure, not elsewhere classified",
    ICD10.K550: "Acute vascular disorders of intestine",
    ICD10.K701: "Alcoholic hepatitis",
    ICD10.K746: "Other and unspecified cirrhosis of liver",
    ICD10.N10: "Acute tubulo-interstitial nephritis",
    ICD10.R99: "Other ill-defined and unspecified causes of mortality",
    ICD10.U071: "COVID-19, virus identified",
    ICD10.U072: "COVID-19, virus not identified",
}
