package com.bank.cbs.controller;

import com.bank.cbs.service.CbsService;
import io.swagger.v3.oas.annotations.Operation;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
public class CbsController {

    private final CbsService cbsService;

    public CbsController(CbsService cbsService) {
        this.cbsService = cbsService;
    }

    @Operation(summary = "Open a CBS account for a completed application")
    @PostMapping("/api/cbs/open-account")
    public ResponseEntity<Map<String, Object>> openAccount(@RequestBody Map<String, Object> request) {
        return ResponseEntity.ok(cbsService.openAccount(request));
    }

    @Operation(summary = "Fund an existing CBS account")
    @PostMapping("/api/cbs/fund-account")
    public ResponseEntity<Map<String, Object>> fundAccount(@RequestBody Map<String, Object> request) {
        try {
            return ResponseEntity.ok(cbsService.fundAccount(request));
        } catch (IllegalArgumentException ex) {
            return ResponseEntity.badRequest().body(Map.of("error", ex.getMessage()));
        }
    }

    @Operation(summary = "Trigger downstream fulfillment actions for the account")
    @PostMapping("/api/cbs/fulfillment")
    public ResponseEntity<Map<String, Object>> triggerFulfillment(@RequestBody Map<String, Object> request) {
        return ResponseEntity.ok(cbsService.triggerFulfillment(request));
    }
}
