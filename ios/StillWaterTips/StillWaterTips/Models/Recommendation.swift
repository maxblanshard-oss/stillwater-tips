import Foundation

struct CurrentConditions: Codable {
    let timestamp: String
    let airTempC: Double
    let windSpeedKph: Double
    let windDirectionLabel: String
    let cloudCoverPct: Double
    let precipitationMm: Double
    let pressureHpa: Double?
    let season: String
    let lightLevel: String
    let timeOfDay: String
    let windBand: String
    let tempBand: String

    enum CodingKeys: String, CodingKey {
        case timestamp
        case airTempC = "air_temp_c"
        case windSpeedKph = "wind_speed_kph"
        case windDirectionLabel = "wind_direction_label"
        case cloudCoverPct = "cloud_cover_pct"
        case precipitationMm = "precipitation_mm"
        case pressureHpa = "pressure_hpa"
        case season
        case lightLevel = "light_level"
        case timeOfDay = "time_of_day"
        case windBand = "wind_band"
        case tempBand = "temp_band"
    }
}

struct EvidenceItem: Codable {
    let snippet: String
    let sourceTitle: String
    let sourceUrl: String?
    let sourceType: String
    let publicationDate: String?
    let trustRating: Double

    enum CodingKeys: String, CodingKey {
        case snippet
        case sourceTitle = "source_title"
        case sourceUrl = "source_url"
        case sourceType = "source_type"
        case publicationDate = "publication_date"
        case trustRating = "trust_rating"
    }
}

struct TacticRecommendation: Codable, Identifiable {
    let rank: Int
    let title: String
    let whatToDo: String
    let whyItWorks: String
    let confidence: String
    let confidenceScore: Double
    let zone: String?
    let depthRange: String?
    let line: String?
    let flies: [String]
    let retrieve: String?
    let evidenceItems: [EvidenceItem]

    var id: Int { rank }

    enum CodingKeys: String, CodingKey {
        case rank, title, confidence, zone, flies, retrieve, line
        case whatToDo = "what_to_do"
        case whyItWorks = "why_it_works"
        case confidenceScore = "confidence_score"
        case depthRange = "depth_range"
        case evidenceItems = "evidence_items"
    }
}

struct RecommendationResponse: Codable {
    let reservoir: Reservoir
    let conditions: CurrentConditions
    let recommendations: [TacticRecommendation]
    let cacheHit: Bool
    let generatedAt: String

    enum CodingKeys: String, CodingKey {
        case reservoir, conditions, recommendations
        case cacheHit = "cache_hit"
        case generatedAt = "generated_at"
    }
}
