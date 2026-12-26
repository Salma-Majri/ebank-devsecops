package com.salmamajri.compte_bancaire_microservice.service;

import jakarta.persistence.EntityManager;
import java.util.List;

public class AccountSearch {
    public List<?> byCurrency(EntityManager em, String currency) {
        return em.createQuery("select a from BankAccount a where a.currency = :currency")
                .setParameter("currency", currency)
                .getResultList();
    }
}