"""Pydantic-models for the artwork object endpoint."""
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

class Constituent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    constituentID: int
    role: Optional[str] = None
    name: Optional[str] = None
    constituentULAN_URL: Optional[str] = None
    constituentWikidata_URL: Optional[str] = None
    gender: Optional[str] = None

class Tag(BaseModel):
    model_config = ConfigDict(extra="forbid")

    term: str
    AAT_URL: Optional[str] = None
    Wikidata_URL: Optional[str] = None

class Measurement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    elementName: Optional[str] = None
    elementDescription: Optional[str] = None
    elementMeasurements: Optional[dict[str, float]] = None

class ArtworkObject(BaseModel):
    model_config = ConfigDict(extra="forbid")

    objectID: int
    accessionNumber: Optional[str] = None
    accessionYear: Optional[str] = None

    isHighlight: Optional[bool] = None
    isPublicDomain: Optional[bool] = None
    isTimelineWork: Optional[bool] = None

    primaryImage: Optional[str] = None
    primaryImageSmall: Optional[str] = None
    additionalImages: list[str] = Field(default_factory=list)

    constituents: Optional[list[Constituent]] = None
    artistRole: Optional[str] = None
    artistPrefix: Optional[str] = None
    artistDisplayName: Optional[str] = None
    artistDisplayBio: Optional[str] = None
    artistSuffix: Optional[str] = None
    artistAlphaSort: Optional[str] = None
    artistNationality: Optional[str] = None
    artistBeginDate: Optional[str] = None
    artistEndDate: Optional[str] = None
    artistGender: Optional[str] = None
    artistWikidata_URL: Optional[str] = None
    artistULAN_URL: Optional[str] = None

    department: Optional[str] = None
    objectName: Optional[str] = None
    title: Optional[str] = None
    culture: Optional[str] = None
    period: Optional[str] = None
    dynasty: Optional[str] = None
    reign: Optional[str] = None
    portfolio: Optional[str] = None

    objectDate: Optional[str] = None
    objectBeginDate: Optional[int] = None
    objectEndDate: Optional[int] = None

    medium: Optional[str] = None
    dimensions: Optional[str] = None
    dimensionsParsed: Any = None
    measurements: Optional[list[Measurement]] = None

    geographyType: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    county: Optional[str] = None
    country: Optional[str] = None
    region: Optional[str] = None
    subregion: Optional[str] = None
    locale: Optional[str] = None
    locus: Optional[str] = None
    excavation: Optional[str] = None
    river: Optional[str] = None

    classification: Optional[str] = None
    rightsAndReproduction: Optional[str] = None
    linkResource: Optional[str] = None
    metadataDate: Optional[str] = None
    repository: Optional[str] = None
    objectURL: Optional[str] = None
    creditLine: Optional[str] = None
    tags: Optional[list[Tag]] = None
    objectWikidata_URL: Optional[str] = None
    GalleryNumber: Optional[str] = None
