import Foundation

enum LoadingState: Equatable {
    case idle
    case fetching
    case loaded
    case error(String)
}

@MainActor
class AppState: ObservableObject {
    @Published var selectedReservoir: Reservoir? {
        didSet {
            // Persist selection
            if let r = selectedReservoir,
               let data = try? JSONEncoder().encode(r) {
                UserDefaults.standard.set(data, forKey: "selected_reservoir")
            }
        }
    }
    @Published var allReservoirs: [Reservoir] = []
    @Published var currentResponse: RecommendationResponse?
    @Published var loadingState: LoadingState = .idle

    private let defaults = UserDefaults.standard

    init() {
        // Restore last selected reservoir
        if let data = defaults.data(forKey: "selected_reservoir"),
           let reservoir = try? JSONDecoder().decode(Reservoir.self, from: data) {
            self.selectedReservoir = reservoir
        }
    }

    func cacheResponse(_ response: RecommendationResponse) {
        if let data = try? JSONEncoder().encode(response) {
            defaults.set(data, forKey: "cached_response_\(response.reservoir.id)")
            defaults.set(Date(), forKey: "cached_date_\(response.reservoir.id)")
        }
    }

    func loadCachedResponse(for reservoirId: Int) -> RecommendationResponse? {
        guard
            let data = defaults.data(forKey: "cached_response_\(reservoirId)"),
            let date = defaults.object(forKey: "cached_date_\(reservoirId)") as? Date,
            Date().timeIntervalSince(date) < 7200
        else { return nil }
        return try? JSONDecoder().decode(RecommendationResponse.self, from: data)
    }
}
