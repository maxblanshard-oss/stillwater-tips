import SwiftUI

struct TodayPlanView: View {
    @EnvironmentObject var appState: AppState

    var body: some View {
        NavigationStack {
            Group {
                if appState.selectedReservoir == nil {
                    VStack(spacing: 16) {
                        Image(systemName: "mappin.circle")
                            .font(.system(size: 48))
                            .foregroundColor(.gray)
                        Text("Select a Reservoir")
                            .font(.headline)
                        Text("Pick a reservoir from the Reservoir tab to see today's tactics.")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                            .multilineTextAlignment(.center)
                    }
                    .padding()
                } else {
                    VStack {
                        if let response = appState.currentResponse {
                            ScrollView {
                                VStack(alignment: .leading, spacing: 16) {
                                    HeaderSection(response: response)

                                    VStack(spacing: 12) {
                                        ForEach(response.recommendations) { tactic in
                                            NavigationLink(destination: EvidenceDetailView(tactic: tactic)) {
                                                TacticCardView(tactic: tactic)
                                            }
                                        }
                                    }
                                    .padding(.horizontal)
                                    .padding(.bottom)
                                }
                            }
                        } else if case .error(let msg) = appState.loadingState {
                            VStack(spacing: 12) {
                                Image(systemName: "exclamationmark.triangle")
                                    .font(.system(size: 40))
                                    .foregroundColor(.orange)
                                Text("Unable to load recommendations")
                                    .font(.headline)
                                Text(msg)
                                    .font(.subheadline)
                                    .foregroundColor(.secondary)
                                    .multilineTextAlignment(.center)
                            }
                            .padding()
                        } else {
                            ProgressView()
                        }
                    }
                }
            }
            .navigationTitle("Today's Plan")
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: {
                        if appState.selectedReservoir != nil {
                            Task {
                                await RecommendationService.shared.loadRecommendations(for: appState)
                            }
                        }
                    }) {
                        Image(systemName: "arrow.clockwise")
                    }
                }
            }
        }
    }
}

struct HeaderSection: View {
    let response: RecommendationResponse

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(response.reservoir.name)
                .font(.title2)
                .fontWeight(.bold)

            HStack(spacing: 16) {
                VStack(alignment: .leading, spacing: 4) {
                    Label("Temperature", systemImage: "thermometer")
                        .font(.caption)
                        .foregroundColor(.secondary)
                    Text("\(String(format: "%.0f", response.conditions.airTempC))°C")
                        .font(.headline)
                }

                VStack(alignment: .leading, spacing: 4) {
                    Label("Wind", systemImage: "wind")
                        .font(.caption)
                        .foregroundColor(.secondary)
                    Text("\(String(format: "%.0f", response.conditions.windSpeedKph)) kph")
                        .font(.headline)
                }

                Spacer()
            }

            Text("Generated at \(response.generatedAt)")
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(8)
        .padding()
    }
}

#Preview {
    TodayPlanView()
        .environmentObject(AppState())
}
