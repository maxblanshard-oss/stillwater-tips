import SwiftUI

struct ContentView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        TabView {
            TodayPlanView()
                .tabItem { Label("Today", systemImage: "fish.fill") }

            ReservoirPickerView()
                .tabItem { Label("Reservoir", systemImage: "map") }

            SettingsView()
                .tabItem { Label("Settings", systemImage: "gear") }
        }
    }
}
