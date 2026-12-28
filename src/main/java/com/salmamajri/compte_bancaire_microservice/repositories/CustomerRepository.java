package com.salmamajri.compte_bancaire_microservice.repositories;

import com.salmamajri.compte_bancaire_microservice.entities.Customer;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.rest.core.annotation.RepositoryRestResource;

@RepositoryRestResource(exported = false)
public interface CustomerRepository extends JpaRepository<Customer,Long> {
}
