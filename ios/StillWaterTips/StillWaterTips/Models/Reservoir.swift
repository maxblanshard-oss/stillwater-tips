import Foundation

struct Reservoir: Codable, Identifiable, Hashable {
    let id: Int
    let name: String
    let region: String
    let lat: Double
    let lng: Double
    let areaHectares: Double?
    let maxDepthM: Double?
    let notes: String?
    let knownBanks: [String]

    enum CodingKeys: String, CodingKey {
        case id, name, region, lat, lng, notes
        case areaHectares = "area_hectares"
        case maxDepthM = "max_depth_m"
        case knownBanks = "known_banks"
    }
}
