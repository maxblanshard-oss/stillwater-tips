import Foundation

@MainActor
class RecommendationService {
    static let shared = RecommendationService()
    private init() {}

    func loadRecommendations(for appState: AppState) async {
        guard let reservoir = appState.selectedReservoir else {
            appState.loadingState = .error("No reservoir selected")
            return
        }

        appState.loadingState = .fetching

        // Show stale cached data immediately while fetching fresh
        if let cached = appState.loadCachedResponse(for: reservoir.id) {
            appState.currentResponse = cached
        }

        do {
            let response = try await APIClient.shared.fetchRecommendations(reservoirId: reservoir.id)
            appState.currentResponse = response
            appState.cacheResponse(response)
            appState.loadingState = .loaded
        } catch {
            if appState.currentResponse != nil {
                // Show stale data rather than blank screen
                appState.loadingState = .loaded
            } else {
                appState.loadingState = .error(error.localizedDescription)
            }
        }
    }

    func loadAllReservoirs(for appState: AppState) async {
        do {
            let reservoirs = try await APIClient.shared.fetchReservoirs()
            appState.allReservoirs = reservoirs
        } catch {
            // Non-fatal: user can retry by reopening reservoir picker
        }
    }
}
