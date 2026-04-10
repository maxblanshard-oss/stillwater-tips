import SwiftUI

@main
struct StillWaterTipsApp: App {
    @StateObject private var appState = AppState()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(appState)
                .task {
                    await RecommendationService.shared.loadAllReservoirs(for: appState)
                    // Auto-load recommendations if we have a saved reservoir
                    if appState.selectedReservoir != nil {
                        await RecommendationService.shared.loadRecommendations(for: appState)
                    }
                }
        }
    }
}
