import SwiftUI

struct TacticCardView: View {
    let tactic: TacticRecommendation

    var confidenceColor: Color {
        switch tactic.confidence.lowercased() {
        case "high": return .green
        case "medium": return .orange
        case "low": return .red
        default: return .gray
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(alignment: .top, spacing: 12) {
                VStack(alignment: .leading, spacing: 4) {
                    Text("\(tactic.rank). \(tactic.title)")
                        .font(.headline)
                        .lineLimit(2)

                    if let zone = tactic.zone {
                        Label(zone, systemImage: "location")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }

                Spacer()

                VStack(alignment: .center, spacing: 2) {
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

            Text(tactic.whatToDo)
                .font(.subheadline)
                .lineLimit(3)
                .foregroundColor(.secondary)

            if !tactic.flies.isEmpty {
                HStack(spacing: 8) {
                    Image(systemName: "hook")
                        .font(.caption)
                        .foregroundColor(.blue)
                    Text(tactic.flies.joined(separator: ", "))
                        .font(.caption)
                        .lineLimit(1)
                }
            }

            HStack {
                Spacer()
                Text("View details")
                    .font(.caption)
                    .foregroundColor(.blue)
                Image(systemImage: "chevron.right")
                    .font(.caption)
                    .foregroundColor(.blue)
            }
        }
        .padding()
        .background(Color(.systemBackground))
        .cornerRadius(8)
        .overlay(
            RoundedRectangle(cornerRadius: 8)
                .stroke(Color(.systemGray3), lineWidth: 1)
        )
    }
}

#Preview {
    TacticCardView(
        tactic: TacticRecommendation(
            rank: 1,
            title: "Dry Fly Upstream",
            whatToDo: "Cast dry flies in small eddies along the bank",
            whyItWorks: "Calm conditions favor surface feeding",
            confidence: "High",
            confidenceScore: 0.87,
            zone: "Near Bank",
            depthRange: "0-1m",
            line: "WF5F",
            flies: ["Adams", "Parachute Adams"],
            retrieve: "Dead drift",
            evidenceItems: []
        )
    )
}
