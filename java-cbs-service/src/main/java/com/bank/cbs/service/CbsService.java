package com.bank.cbs.service;

import com.bank.cbs.model.Account;
import com.bank.cbs.model.TransactionRecord;
import com.bank.cbs.repository.AccountRepository;
import com.bank.cbs.repository.TransactionRepository;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;
import java.util.Random;
import java.util.UUID;

@Service
public class CbsService {

    private final AccountRepository accountRepository;
    private final TransactionRepository transactionRepository;
    private final Random random = new Random();

    public CbsService(AccountRepository accountRepository, TransactionRepository transactionRepository) {
        this.accountRepository = accountRepository;
        this.transactionRepository = transactionRepository;
    }

    public Map<String, Object> openAccount(Map<String, Object> request) {
        String applicationId = safeString(request.get("application_id"));
        String customerId = safeString(request.getOrDefault("customer_id", "CUST-" + UUID.randomUUID()));
        String accountType = safeString(request.getOrDefault("account_type", "savings"));
        String currency = safeString(request.getOrDefault("currency", "INR"));

        String accountNumber = generateAccountNumber();
        Account account = new Account();
        account.setAccountNumber(accountNumber);
        account.setApplicationId(applicationId);
        account.setAccountType(accountType);
        account.setCurrency(currency);
        account.setStatus("opened");
        account.setBalance(BigDecimal.ZERO);
        account.setOpenedAt(Instant.now());

        Account saved = accountRepository.save(account);

        Map<String, Object> response = new HashMap<>();
        response.put("application_id", applicationId);
        response.put("account_id", "ACCT-" + UUID.randomUUID());
        response.put("customer_id", customerId);
        response.put("account_number", saved.getAccountNumber());
        response.put("status", saved.getStatus());
        response.put("opened_at", saved.getOpenedAt().toString());
        response.put("details", request);
        return response;
    }

    public Map<String, Object> fundAccount(Map<String, Object> request) {
        String accountNumber = safeString(request.get("account_number"));
        BigDecimal amount = parseAmount(request.get("amount"));

        if (accountNumber.isEmpty()) {
            throw new IllegalArgumentException("Missing account_number");
        }

        if (amount.compareTo(BigDecimal.ZERO) <= 0) {
            throw new IllegalArgumentException("Amount must be greater than zero");
        }

        Account account = accountRepository.findByAccountNumber(accountNumber)
                .orElseThrow(() -> new IllegalArgumentException("Account not found: " + accountNumber));

        account.setBalance(account.getBalance().add(amount));
        accountRepository.save(account);

        TransactionRecord transaction = new TransactionRecord();
        transaction.setTransactionId("TXN-" + UUID.randomUUID());
        transaction.setAccountNumber(accountNumber);
        transaction.setTransactionType("credit");
        transaction.setAmount(amount);
        transaction.setCurrency(account.getCurrency());
        transaction.setStatus("completed");
        transaction.setTimestamp(Instant.now());
        transactionRepository.save(transaction);

        Map<String, Object> response = new HashMap<>();
        response.put("account_number", accountNumber);
        response.put("amount", amount);
        response.put("transaction_id", transaction.getTransactionId());
        response.put("status", "credited");
        response.put("timestamp", transaction.getTimestamp().toString());
        response.put("balance", account.getBalance());
        return response;
    }

    public Map<String, Object> triggerFulfillment(Map<String, Object> request) {
        String accountNumber = safeString(request.get("account_number"));
        Object servicesObj = request.get("services");
        Map<String, Object> services = new HashMap<>();

        if (servicesObj instanceof Map<?, ?>) {
            ((Map<?, ?>) servicesObj).forEach((key, value) -> services.put(String.valueOf(key), value));
        }

        Map<String, Object> response = new HashMap<>();
        response.put("account_number", accountNumber);
        response.put("status", "fulfillment_triggered");
        response.put("services", services);
        response.put("triggered_at", Instant.now().toString());
        response.put("message", "Welcome kit, passbook, cheque book, debit card, and digital banking activation processes have been initiated.");
        return response;
    }

    private String safeString(Object value) {
        return value == null ? "" : String.valueOf(value).trim();
    }

    private BigDecimal parseAmount(Object amountValue) {
        if (amountValue instanceof Number) {
            return new BigDecimal(((Number) amountValue).toString());
        }
        if (amountValue instanceof String) {
            try {
                return new BigDecimal((String) amountValue);
            } catch (NumberFormatException ignored) {
            }
        }
        return BigDecimal.ZERO;
    }

    private String generateAccountNumber() {
        int randomDigits = 100000 + random.nextInt(900000);
        return "ACCT-" + Instant.now().toEpochMilli() + randomDigits;
    }
}
