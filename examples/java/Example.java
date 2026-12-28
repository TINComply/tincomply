// TIN Comply API with Java's built-in HTTP client (Java 11 or later). Set TINCOMPLY_API_KEY first.
// Run: java Example.java
// The responses are printed as JSON; use your JSON library of choice to read the fields.
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public class Example {
    static final String BASE = "https://www.tincomply.com/api/v1";
    static final HttpClient CLIENT = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(20)).build();

    static String post(String path, String json) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(BASE + path))
                .timeout(Duration.ofSeconds(60))
                .header("X-API-Key", System.getenv("TINCOMPLY_API_KEY"))
                .header("Content-Type", "application/json")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json))
                .build();
        return send(request);
    }

    static String get(String path) throws Exception {
        return send(HttpRequest.newBuilder(URI.create(BASE + path)).header("Accept", "application/json").GET().build());
    }

    static String send(HttpRequest request) throws Exception {
        HttpResponse<String> response = CLIENT.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() != 200) {
            throw new RuntimeException("HTTP " + response.statusCode() + ": " + response.body());
        }
        return response.body();
    }

    public static void main(String[] args) throws Exception {
        if (System.getenv("TINCOMPLY_API_KEY") == null) {
            System.err.println("Set TINCOMPLY_API_KEY first.");
            System.exit(1);
        }
        System.out.println("IRS TIN match:");
        // A result with "completed": false is not ready yet: call /request-details with the id later.
        System.out.println(post("/validate/irs-tin-name-matching",
                "{\"tin\": \"13-0871985\", \"name\": \"International Business Machines Corp\"}"));

        System.out.println("Sanctions screening:");
        System.out.println(post("/validate/list-sanctions", "{\"name\": \"Acme Supply LLC\"}"));

        System.out.println("Service status:");
        System.out.println(get("/status"));
    }
}
