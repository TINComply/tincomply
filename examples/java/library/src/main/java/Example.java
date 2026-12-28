// TIN Comply API with the com.tincomply:tincomply library. Set TINCOMPLY_API_KEY first.
//
//   mvn -q compile exec:java
import com.tincomply.TinComplyClient;
import com.tincomply.TinComplyException;
import java.time.Duration;
import java.util.List;
import java.util.Map;

public class Example {
    public static void main(String[] args) {
        TinComplyClient client = new TinComplyClient(); // reads TINCOMPLY_API_KEY
        try {
            Map<String, Object> response = client.tinMatch("13-0871985", "International Business Machines Corp");
            if (!TinComplyClient.isComplete(response)) {
                // The IRS was unavailable. TIN Comply retries; wait for the final answer.
                response = client.waitForResult((String) response.get("id"), Duration.ofMinutes(5), Duration.ofSeconds(5));
            }
            Map<?, ?> irs = (Map<?, ?>) response.get("irsTinNameMatchingResult");
            System.out.println("IRS TIN match: " + irs.get("message") + " | match: " + TinComplyClient.irsMatch(response));

            response = client.screenSanctions("Acme Supply LLC");
            Map<?, ?> sanctions = (Map<?, ?>) response.get("listSanctionsMatchResult");
            Object hits = sanctions.get("results");
            System.out.println("Sanctions screening: " + (hits instanceof List ? ((List<?>) hits).size() : 0) + " possible match(es)");

            for (Map.Entry<String, Object> entry : client.status().entrySet()) {
                if (entry.getValue() instanceof Map) {
                    System.out.println(entry.getKey() + ": " + ((Map<?, ?>) entry.getValue()).get("message"));
                }
            }
        } catch (TinComplyException error) {
            System.err.println("TIN Comply error: " + error.getMessage());
            System.exit(1);
        }
    }
}
