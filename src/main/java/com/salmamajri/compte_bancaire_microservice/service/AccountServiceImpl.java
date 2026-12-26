package com.salmamajri.compte_bancaire_microservice.service;

import com.salmamajri.compte_bancaire_microservice.dto.BankAccountRequestDTO;
import com.salmamajri.compte_bancaire_microservice.dto.BankAccountResponseDTO;
import com.salmamajri.compte_bancaire_microservice.entities.BankAccount;
import com.salmamajri.compte_bancaire_microservice.mappers.AccountMapper;
import com.salmamajri.compte_bancaire_microservice.repositories.BankAccountRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.Date;
import java.util.UUID;

@Service
@Transactional
public class AccountServiceImpl implements AccountService {

    @Autowired
    private BankAccountRepository bankAccountRepository;
    @Autowired
    private AccountMapper accountMapper;

    @Override
    public BankAccountResponseDTO addAccount(BankAccountRequestDTO bankAccountDTO) {
        //validateBalance(bankAccountDTO.getBalance());

        BankAccount bankAccount = BankAccount.builder()
                .id(UUID.randomUUID().toString())
                .createdAt(new Date().getTime())
                .balance(bankAccountDTO.getBalance())
                .type(bankAccountDTO.getType())
                .currency(bankAccountDTO.getCurrency())
                .build();

        BankAccount saveBankAccount = bankAccountRepository.save(bankAccount);
        return accountMapper.fromBankAccount(saveBankAccount);
    }

    @Override
    public BankAccountResponseDTO updateAccount(String id, BankAccountRequestDTO bankAccountDTO) {
        validateBalance(bankAccountDTO.getBalance());

        BankAccount bankAccount = BankAccount.builder()
                .id(id)
                .createdAt(new Date().getTime())
                .balance(bankAccountDTO.getBalance())
                .type(bankAccountDTO.getType())
                .currency(bankAccountDTO.getCurrency())
                .build();

        BankAccount saveBankAccount = bankAccountRepository.save(bankAccount);
        return accountMapper.fromBankAccount(saveBankAccount);
    }

    private void validateBalance(Double balance) {
        if (balance == null || balance < 0) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Solde invalide");
        }
    }
}