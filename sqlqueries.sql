create schema office
use office
create table employes(
id int primary key auto_increment,
name varchar(50) unique ,
age int,
salary varchar(50) 

)
drop table employes
insert into employes(name,age,salary)
values("siva",45,"30000"),
	  ("umesh",30,"20000"),
      ("athi",35,"10000");
insert into employes(name,age,salary)
values("rahul",50,"50000");     
select * from employes;
update employes set age=28 where name="athi";
delete from employes where age=45;
set SQL_SAFE_UPDATES=0;
truncate table employes;
insert into employes(name,age,salary)
values("vijay",60,"5000");
alter table employes change salary salaries varchar(100);
alter table employes change salaries salary varchar(50);
delete from employes where age=60;