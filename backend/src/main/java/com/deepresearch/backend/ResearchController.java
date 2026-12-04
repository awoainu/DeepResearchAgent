
package com.deepresearch.backend;


import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/research")
public class ResearchController {

    private final PythonAgentClient pythonAgentClient;

    public ResearchController(PythonAgentClient pythonAgentClient) {
        this.pythonAgentClient = pythonAgentClient;
    }

    @PostMapping("/quick")
    public QuickResearchResponse quickResearch(
            @RequestBody Map<String, String> request) {

        String researchTopic = request.get("research_topic");

        return pythonAgentClient.quickResearch(researchTopic);
    }
}


