package com.salmamajri.compte_bancaire_microservice;

import com.jayway.jsonpath.JsonPath;
import com.salmamajri.compte_bancaire_microservice.repositories.BankAccountRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
class AccountApiTests {

    @Autowired
    private MockMvc mvc;
    @Autowired
    private BankAccountRepository repository;

    private static final String BODY =
            "{\"balance\":100,\"currency\":\"MAD\",\"type\":\"CURRENT_ACCOUNT\"}";

    @Test
    void createsAccount() throws Exception {
        mvc.perform(post("/api/bankAccounts").contentType("application/json").content(BODY))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.currency").value("MAD"));
    }

    @Test
    void listsAccounts() throws Exception {
        mvc.perform(get("/api/bankAccounts")).andExpect(status().isOk());
    }

    @Test
    void deletesAccount() throws Exception {
        String json = mvc.perform(post("/api/bankAccounts").contentType("application/json").content(BODY))
                .andReturn().getResponse().getContentAsString();
        String id = JsonPath.read(json, "$.id");

        mvc.perform(delete("/api/bankAccounts/" + id)).andExpect(status().isOk());

        assertFalse(repository.existsById(id));
    }

    @Test
    void rejectsNegativeBalance() throws Exception {
        mvc.perform(post("/api/bankAccounts").contentType("application/json")
                        .content(BODY.replace("100", "-50")))
                .andExpect(status().isBadRequest());
    }
}