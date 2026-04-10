import Foundation

enum APIError: Error, LocalizedError {
    case invalidURL
    case httpError(Int)
    case decodingError(Error)
    case networkError(Error)

    var errorDescription: String? {
        switch self {
        case .invalidURL: return "Invalid URL configuration"
        case .httpError(let code): return "Server error \(code)"
        case .decodingError(let e): return "Data error: \(e.localizedDescription)"
        case .networkError(let e): return "Network error: \(e.localizedDescription)"
        }
    }
}

struct APIClient {
    static let shared = APIClient()

    // Set this to your backend URL. Can override in Debug.xcconfig.
    // Default points to localhost for development.
    private let baseURL: String = {
        if let url = Bundle.main.object(forInfoDictionaryKey: "BACKEND_BASE_URL") as? String,
           !url.isEmpty {
            return url
        }
        return "http://localhost:8000"
    }()

    private let bearerToken: String = {
        Bundle.main.object(forInfoDictionaryKey: "BEARER_TOKEN") as? String ?? "dev-token"
    }()

    private let decoder: JSONDecoder = JSONDecoder()

    private init() {}

    private func request<T: Decodable>(_ path: String, queryItems: [URLQueryItem] = []) async throws -> T {
        var components = URLComponents(string: baseURL + path)
        if !queryItems.isEmpty {
            components?.queryItems = queryItems
        }
        guard let url = components?.url else { throw APIError.invalidURL }

        var req = URLRequest(url: url, timeoutInterval: 15)
        req.setValue("Bearer \(bearerToken)", forHTTPHeaderField: "Authorization")

        let (data, response) = try await URLSession.shared.data(for: req)
        guard let http = response as? HTTPURLResponse else {
            throw APIError.networkError(URLError(.badServerResponse))
        }
        guard (200..<300).contains(http.statusCode) else {
            throw APIError.httpError(http.statusCode)
        }

        do {
            return try decoder.decode(T.self, from: data)
        } catch {
            throw APIError.decodingError(error)
        }
    }

    func fetchReservoirs() async throws -> [Reservoir] {
        try await request("/api/v1/reservoirs")
    }

    func fetchRecommendations(reservoirId: Int) async throws -> RecommendationResponse {
        try await request("/api/v1/recommendations", queryItems: [
            URLQueryItem(name: "reservoir_id", value: String(reservoirId)),
        ])
    }
}
