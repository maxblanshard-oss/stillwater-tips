import SwiftUI

struct EvidenceDetailView: View {
    let tactic: TacticRecommendation
    @Environment(\.dismiss) var dismiss

    var confidenceColor: Color {
        switch tactic.confidence.lowercased() {
        case "high": return .green
        case "medium": return .orange
        case "low": return .red
        default: return .gray
        }
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 20) {
                    // Header Card
                    VStack(alignment: .leading, spacing: 12) {
                        HStack(alignment: .top) {
                            VStack(alignment: .leading, spacing: 8) {
                                Text(tactic.title)
                                    .font(.title2)
                                    .fontWeight(.bold)

                                HStack(spacing: 12) {
                                    Label("\(tactic.rank)", systemImage: "number.circle")
                                        .font(.caption)
                                        .foregroundColor(.secondary)

                                    if let zone = tactic.zone {
                                        Label(zone, systemImage: "location.fill")
                                            .font(.caption)
                                            .foregroundColor(.secondary)
                                    }
                                }
                            }

                            Spacer()

                            VStack(alignment: .center, spacing: 4) {
                                Text(tactic.confidence)
                                    .font(.caption)
                                    .fontWeight(.semibold)
                                    .foregroundColor(.white)
                                    .padding(.vertical, 4)
                                    .padding(.horizontal, 8)
                                    .background(confidenceColor)
                                    .cornerRadius(4)

                                Text("\(String(format: "%.0f", tactic.confidenceScore * 100))%")
                                    .font(.caption2)
                                    .foregroundColor(.secondary)
                            }
                        }
                    }
                    .padding()
                    .background(Color(.systemGray6))
                    .cornerRadius(8)
                    .padding(.horizontal)
                    .padding(.top)

                    // Main Details
                    VStack(alignment: .leading, spacing: 16) {
                        Section {
                            VStack(alignment: .leading, spacing: 8) {
                                Text("What To Do")
                                    .font(.headline)
                                Text(tactic.whatToDo)
                                    .font(.body)
                                    .foregroundColor(.secondary)
                            }
                        }

                        Section {
                            VStack(alignment: .leading, spacing: 8) {
                                Text("Why It Works")
                                    .font(.headline)
                                Text(tactic.whyItWorks)
                                    .font(.body)
                                    .foregroundColor(.secondary)
                            }
                        }

                        if !tactic.flies.isEmpty {
                            Section {
                                VStack(alignment: .leading, spacing: 8) {
                                    Text("Recommended Flies")
                                        .font(.headline)
                                    VStack(alignment: .leading, spacing: 6) {
                                        ForEach(tactic.flies, id: \.self) { fly in
                                            HStack {
                                                Image(systemName: "hook.circle.fill")
                                                    .foregroundColor(.blue)
                                                Text(fly)
                                                    .font(.body)
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        if let depthRange = tactic.depthRange {
                            Section {
                                HStack {
                                    VStack(alignment: .leading, spacing: 4) {
                                        Text("Depth Range")
                                            .font(.caption)
                                            .foregroundColor(.secondary)
                                        Text(depthRange)
                                            .font(.body)
                                            .fontWeight(.semibold)
                                    }
                                    Spacer()
                                }
                            }
                        }

                        if let line = tactic.line {
                            Section {
                                HStack {
                                    VStack(alignment: .leading, spacing: 4) {
                                        Text("Line Type")
                                            .font(.caption)
                                            .foregroundColor(.secondary)
                                        Text(line)
                                            .font(.body)
                                            .fontWeight(.semibold)
                                    }
                                    Spacer()
                                }
                            }
                        }

                        if let retrieve = tactic.retrieve {
                            Section {
                                HStack {
                                    VStack(alignment: .leading, spacing: 4) {
                                        Text("Retrieve Style")
                                            .font(.caption)
                                            .foregroundColor(.secondary)
                                        Text(retrieve)
                                            .font(.body)
                                            .fontWeight(.semibold)
                                    }
                                    Spacer()
                                }
                            }
                        }
                    }
                    .padding(.horizontal)

                    // Evidence Section
                    if !tactic.evidenceItems.isEmpty {
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Supporting Evidence")
                                .font(.headline)
                                .padding(.horizontal)

                            VStack(spacing: 12) {
                                ForEach(tactic.evidenceItems, id: \.snippet) { evidence in
                                    EvidenceItemView(evidence: evidence)
                                }
                            }
                            .padding(.horizontal)
                        }
                    }

                    Spacer(minLength: 20)
                }
            }
            .navigationTitle("Tactic Details")
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

struct EvidenceItemView: View {
    let evidence: EvidenceItem

    var trustColor: Color {
        if evidence.trustRating >= 0.8 { return .green }
        if evidence.trustRating >= 0.5 { return .orange }
        return .red
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .top, spacing: 8) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(evidence.sourceTitle)
                        .font(.caption)
                        .fontWeight(.semibold)
                        .lineLimit(2)

                    Text(evidence.snippet)
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .lineLimit(3)
                }

                Spacer(minLength: 8)

                VStack(alignment: .center, spacing: 2) {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundColor(trustColor)
                        .font(.caption)

                    Text("\(String(format: "%.0f", evidence.trustRating * 100))%")
                        .font(.caption2)
                        .foregroundColor(.secondary)
                }
            }

            HStack(spacing: 8) {
                Label(evidence.sourceType, systemImage: "link.circle")
                    .font(.caption2)
                    .foregroundColor(.secondary)

                if let date = evidence.publicationDate {
                    Text(date)
                        .font(.caption2)
                        .foregroundColor(.secondary)
                }

                Spacer()

                if let url = evidence.sourceUrl {
                    Link(destination: URL(string: url) ?? URL(fileURLWithPath: "")) {
                        Image(systemName: "arrow.up.right.square")
                            .foregroundColor(.blue)
                            .font(.caption)
                    }
                }
            }
        }
        .padding()
        .background(Color(.systemGray6))
        .cornerRadius(8)
    }
}

#Preview {
    EvidenceDetailView(
        tactic: TacticRecommendation(
            rank: 1,
            title: "Dry Fly Upstream",
            whatToDo: "Cast dry flies in small eddies along the bank",
            whyItWorks: "Calm conditions favor surface feeding. Fish are more likely to rise to dry flies in low wind situations.",
            confidence: "High",
            confidenceScore: 0.87,
            zone: "Near Bank",
            depthRange: "0-1m",
            line: "WF5F",
            flies: ["Adams", "Parachute Adams", "Elk Hair Caddis"],
            retrieve: "Dead drift",
            evidenceItems: [
                EvidenceItem(
                    snippet: "Dry fly fishing is most effective in calm conditions",
                    sourceTitle: "Fly Fishing Magazine",
                    sourceUrl: "https://example.com",
                    sourceType: "Magazine",
                    publicationDate: "2024-03-15",
                    trustRating: 0.85
                )
            ]
        )
    )
}
