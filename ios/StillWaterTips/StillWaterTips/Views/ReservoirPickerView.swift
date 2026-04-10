import SwiftUI

struct ReservoirPickerView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        NavigationStack {
            Group {
                if appState.allReservoirs.isEmpty {
                    VStack(spacing: 16) {
                        ProgressView()
                        Text("Loading reservoirs...")
                            .foregroundColor(.secondary)
                    }
                    .padding()
                } else {
                    List(appState.allReservoirs, id: \.id) { reservoir in
                        Button(action: {
                            appState.selectedReservoir = reservoir
                            Task {
                                await RecommendationService.shared.loadRecommendations(for: appState)
                            }
                        }) {
                            VStack(alignment: .leading, spacing: 4) {
                                HStack {
                                    Text(reservoir.name)
                                        .font(.headline)
                                        .foregroundColor(.primary)

                                    Spacer()

                                    if appState.selectedReservoir?.id == reservoir.id {
                                        Image(systemName: "checkmark.circle.fill")
                                            .foregroundColor(.blue)
                                    }
                                }

                                Text(reservoir.region)
                                    .font(.caption)
                                    .foregroundColor(.secondary)

                                if let area = reservoir.areaHectares {
                                    HStack(spacing: 12) {
                                        Label(String(format: "%.0f ha", area), systemImage: "square.fill")
                                            .font(.caption2)
                                            .foregroundColor(.secondary)

                                        if let depth = reservoir.maxDepthM {
                                            Label(String(format: "%.0f m deep", depth), systemImage: "arrow.down.to.line")
                                                .font(.caption2)
                                                .foregroundColor(.secondary)
                                        }
                                    }
                                }

                                if let notes = reservoir.notes {
                                    Text(notes)
                                        .font(.caption)
                                        .foregroundColor(.secondary)
                                        .lineLimit(2)
                                }
                            }
                            .padding(.vertical, 4)
                        }
                    }
                }
            }
            .navigationTitle("Select Reservoir")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: {
                        Task {
                            await RecommendationService.shared.loadAllReservoirs(for: appState)
                        }
                    }) {
                        Image(systemName: "arrow.clockwise")
                    }
                }
            }
        }
    }
}

#Preview {
    ReservoirPickerView()
        .environmentObject(AppState())
}
