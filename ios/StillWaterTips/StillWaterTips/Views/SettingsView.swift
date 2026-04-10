import SwiftUI

struct SettingsView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        NavigationStack {
            Form {
                Section(header: Text("Current Selection")) {
                    if let reservoir = appState.selectedReservoir {
                        VStack(alignment: .leading, spacing: 8) {
                            Text(reservoir.name)
                                .font(.headline)
                            Text(reservoir.region)
                                .font(.caption)
                                .foregroundColor(.secondary)

                            if let area = reservoir.areaHectares {
                                Text(String(format: "Area: %.0f hectares", area))
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }

                            if let depth = reservoir.maxDepthM {
                                Text(String(format: "Max Depth: %.0f meters", depth))
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }

                            Button(action: {
                                appState.selectedReservoir = nil
                            }) {
                                Text("Clear Selection")
                                    .foregroundColor(.red)
                            }
                        }
                    } else {
                        Text("No reservoir selected")
                            .foregroundColor(.secondary)
                    }
                }

                Section(header: Text("Cache")) {
                    if let response = appState.currentResponse {
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Cached recommendations available")
                                .font(.subheadline)
                            Text("Generated: \(response.generatedAt)")
                                .font(.caption)
                                .foregroundColor(.secondary)

                            if response.cacheHit {
                                Label("Served from cache", systemImage: "checkmark.circle.fill")
                                    .font(.caption)
                                    .foregroundColor(.green)
                            }

                            Button(action: {
                                if let id = appState.selectedReservoir?.id {
                                    UserDefaults.standard.removeObject(forKey: "cached_response_\(id)")
                                    UserDefaults.standard.removeObject(forKey: "cached_date_\(id)")
                                    appState.currentResponse = nil
                                }
                            }) {
                                Text("Clear Cache")
                                    .foregroundColor(.red)
                            }
                        }
                    } else {
                        Text("No cached data")
                            .foregroundColor(.secondary)
                    }
                }

                Section(header: Text("About")) {
                    HStack {
                        Text("Version")
                        Spacer()
                        Text("1.0.0")
                            .foregroundColor(.secondary)
                    }

                    HStack {
                        Text("Backend")
                        Spacer()
                        Text("Available")
                            .foregroundColor(.green)
                    }

                    VStack(alignment: .leading, spacing: 8) {
                        Text("StillWater Tips")
                            .font(.headline)
                        Text("A real-time tactical recommendation system for stillwater fly fishing.")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
            }
            .navigationTitle("Settings")
        }
    }
}

#Preview {
    SettingsView()
        .environmentObject(AppState())
}
