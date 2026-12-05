use commerce;
select 
    count(`用户ID`) as 总订单数, 
    count(distinct `用户ID`) as 真实购买人数,
    count(`用户ID`) / count(distinct `用户ID`) as 人均购买次数
from user_info
where `行为类型`="buy";
select count(*) from
user_info
where `行为类型`="buy"
group by (`用户ID`)
having count(*)>=2;
select count(distinct `用户ID` ) as "真实购买人数"
from user_info;
-- 用 (复购人数) 除以 (总人数)
select (select count(*) from (
        select `用户ID` from user_info 
        where `行为类型`="buy"
        group by `用户ID` 
        having count(*) >= 2
    ) as repeat_buyers
) / (select count(distinct `用户ID`) from user_info
where `行为类型`="buy"
) as 复购率;
select * from user_info limit 5;
-- 计算buy和addbuy比例
select avg(
case
	when `行为类型`="buy"
    then 0
    when `行为类型`="addbuy"
    then 1
end)
 as `加购占比`
  from user_info;
-- 看看品牌加购率差异
select 
    `品牌`,
    count(*) as 总行为数,
    sum(case
    when `行为类型` = 'addbuy' 
    then 1 
    else 0 
    end) as 加购数,
    round(sum(case when `行为类型` = 'addbuy' then 1.0 else 0 end) / count(*), 4) as 加购率
from user_info
group by `品牌`
order by 加购率 desc;



